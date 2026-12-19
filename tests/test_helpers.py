import numpy as np
import pytest

from ccm import benford
from ccm.anomaly import IsolationForest
from ccm.config import Thresholds
from ccm.gst import gstin_check_char, gstin_problems, make_gstin
from ccm.money import format_inr
from ccm.textnorm import address_match, invoice_key, normalise_invoice_no, similarity


def test_known_valid_gstin():
    assert gstin_check_char("27AAPFU0939F1Z") == "V"
    assert gstin_problems("27AAPFU0939F1ZV") == []


def test_gstin_problems():
    g = make_gstin("23", "ABCPD1234E")
    assert gstin_problems(g, "ABCPD1234E", "23") == []
    bad = g[:14] + ("A" if g[14] != "A" else "B")
    assert any("check character" in p for p in gstin_problems(bad))
    assert any("PAN" in p for p in gstin_problems(g, "ZZZPD1234E"))
    assert any("state" in p for p in gstin_problems(g, None, "27"))
    assert gstin_problems("not-a-gstin") == ["GSTIN is not in the 15-character format"]


@pytest.mark.parametrize(
    "a,b",
    [
        ("INV-0042", "INV/42"),
        ("SGT/2025-26/0108", "SGT/25-26/108"),
        ("SGT/2025-26/0108", "SGT/2025-26/O1O8"),
        ("SCP/2025-26/0821", "SCP/2O25-26/0821"),  # a swapped O inside the year token (a bug found on the first test seeds)
        ("TI000843", "T1000843"),
        ("ab 12", "AB12"),
    ],
)
def test_normalised_numbers_match(a, b):
    assert normalise_invoice_no(a) == normalise_invoice_no(b)


def test_exact_key_and_similarity():
    assert invoice_key(" inv 42 ") == "INV42"
    assert similarity("ABC", "ABC") == 1.0
    assert similarity("1042", "1043") == pytest.approx(0.75)


def test_address_match_needs_same_pin():
    a = "12, MG Road, Vijay Nagar, Indore - 452001"
    assert address_match(a, "12, MG RD., VIJAY NAGAR, INDORE - 452001")
    assert not address_match(a, "12, MG Road, Vijay Nagar, Indore - 452002")


def test_format_inr():
    assert format_inr(1234567.5) == "₹12,34,567.50"
    assert format_inr(100000, 0) == "₹1,00,000"
    assert format_inr(-999) == "-₹999.00"


def test_benford_basics():
    assert benford.EXPECTED.sum() == pytest.approx(1.0)
    perfect = benford.EXPECTED * 100_000
    assert benford.mad(perfect) == pytest.approx(0, abs=1e-12)
    assert benford.chi_square(perfect)[1] == pytest.approx(1.0)
    assert benford.expected_mad(100) > benford.expected_mad(1000)


def test_benford_flags_uniform_amounts():
    rng = np.random.default_rng(0)
    natural = np.exp(rng.normal(11, 1.6, 2000))
    invented = rng.uniform(40_000, 99_999, 2000)
    for amounts, expect_flag in ((natural, False), (invented, True)):
        obs = benford.counts(amounts)
        excess = benford.mad(obs) - benford.expected_mad(int(obs.sum()))
        flagged = excess > 0.006 and benford.chi_square(obs)[1] < 0.001
        assert flagged is expect_flag


def test_isolation_forest_scores_outlier_higher_and_is_deterministic():
    rng = np.random.default_rng(1)
    x = np.vstack([rng.normal(0, 1, (500, 3)), [[8, 8, 8]]])
    s1 = IsolationForest(seed=3).fit(x).score(x)
    s2 = IsolationForest(seed=3).fit(x).score(x)
    assert np.array_equal(s1, s2)
    assert s1[-1] == s1.max() and s1[-1] > 0.6


def test_thresholds_reject_unknown_keys(tmp_path):
    p = tmp_path / "t.json"
    p.write_text('{"price_tolerance": 0.05, "weekend_days": [5, 6]}')
    th = Thresholds.load(p)
    assert th.price_tolerance == 0.05 and th.weekend_days == (5, 6)
    p.write_text('{"no_such_threshold": 1}')
    with pytest.raises(ValueError):
        Thresholds.load(p)
