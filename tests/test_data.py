import pytest

from core import data


@pytest.fixture(scope="module")
def d():
    return data.load()


def test_matched_stack_has_133_incidents(d):
    # Table 1: 133 matched incidents in the expanded sample
    assert d["matched_stack"]["incident_id"].nunique() == 133


def test_matched_stack_v2_has_78_incidents(d):
    # Table 1: 78 matched incidents in the core sample
    assert d["matched_stack_v2"]["incident_id"].nunique() == 78


def test_matched_stack_v2_group_sizes(d):
    # Table A.6: 78 affected incidents, 1,007 matched-control observations
    v2 = d["matched_stack_v2"]
    assert (v2["affected"].sum(), (1 - v2["affected"]).sum()) == (78, 1007)


def test_flow_coverage_audit_sample_sizes(d):
    # Table 2: 136 coverage-qualified affected incidents, 1,586 controls
    fca = d["flow_coverage_audit"]
    assert (fca["affected"].sum(), (1 - fca["affected"]).sum()) == (136, 1586)
