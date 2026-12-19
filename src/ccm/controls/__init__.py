"""Control tests. Importing this package registers every control in ``REGISTRY``."""

from ccm.controls import access, journals, payables, procurement, vendors  # noqa: F401
from ccm.controls.base import REGISTRY, ControlResult, ControlSpec, Finding

__all__ = ["REGISTRY", "ControlResult", "ControlSpec", "Finding", "run_all"]

ORDER = ["AP-01", "AP-02", "AP-03", "P2P-01", "P2P-02", "VM-01", "VM-02", "SOD-01", "SOD-02", "AC-03", "GL-01", "GL-02", "GL-03"]


def run_all(ds, th, only=None):  # type: ignore[no-untyped-def]
    results = []
    for spec, fn in sorted(REGISTRY, key=lambda x: ORDER.index(x[0].control_id)):
        if only and spec.control_id not in only:
            continue
        findings, pop, desc = fn(ds, th)
        findings.sort(key=lambda f: f.finding_id)
        results.append(ControlResult(spec, findings, pop, desc))
    return results
