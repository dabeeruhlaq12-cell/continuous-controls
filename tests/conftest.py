import copy

import pytest

from ccm.data import Dataset
from ccm.synth import SynthConfig, generate


@pytest.fixture(scope="session")
def seeded():
    return generate(SynthConfig(seed=1))


@pytest.fixture(scope="session")
def clean_year():
    ds, _ = generate(SynthConfig(seed=3, inject=False))
    return ds


@pytest.fixture
def clean(clean_year):
    """A fresh copy of the clean year that a test may modify."""
    return Dataset({k: v.copy(deep=True) for k, v in clean_year.tables.items()}, copy.copy(clean_year.fingerprints))
