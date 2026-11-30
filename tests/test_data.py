import numpy as np
import pandas as pd
import pytest

from core import data


@pytest.fixture(scope="module")
def d():
    return data.load()


def test_matched_stack_counts_and_day90(d):
    # Table 1 & Table A.2: 133 affected incidents, 2,053 controls, 125 complete at day 90
    ms_df = d["matched_stack"]
    assert ms_df["incident_id"].nunique() == 133
    assert (ms_df["affected"].sum(), (1 - ms_df["affected"]).sum()) == (133, 2053)
    assert ms_df.loc[ms_df["analytic90"], "incident_id"].nunique() == 125


def test_matched_stack_severity_transforms(d):
    ms_df = d["matched_stack"]
    assert (ms_df["sev_cap"].dropna() <= 1.0).all()
    pd.testing.assert_series_equal(
        ms_df["log_sev"], np.log1p(ms_df["severity_frac"]), check_names=False
    )


def test_matched_stack_v2_counts_and_day90(d):
    # Table 1 & Table A.6: 78 affected incidents, 1,007 controls, 71 complete at day 90
    v2 = d["matched_stack_v2"]
    assert v2["incident_id"].nunique() == 78
    assert (v2["affected"].sum(), (1 - v2["affected"]).sum()) == (78, 1007)
    assert v2.loc[v2["analytic90"], "incident_id"].nunique() == 71
    assert v2["y"].notna().all()


def test_flow_coverage_audit_sample_and_states(d):
    # Table 2 & Table A.17: 136 coverage-qualified affected incidents, 1,586 controls
    fca = d["flow_coverage_audit"]
    assert (fca["affected"].sum(), (1 - fca["affected"]).sum()) == (136, 1586)
    assert (fca["flow_obs_share_180"] >= 0.5).all()
    assert fca["pnr180_raw"].notna().all()
    assert set(fca["recovered180"].unique()).issubset({0.0, 1.0})
    assert set(fca["severe180"].unique()).issubset({0.0, 1.0})
