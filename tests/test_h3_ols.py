import pytest
import statsmodels.formula.api as smf

from core import data


def test_h3_severity_interaction_matches_table_a15():
    ms_df = data.load()["matched_stack"].copy()

    model = smf.ols(
        "caf_0_7_w ~ affected + affected:sev_cap + log_pre_tvl + C(incident_id)",
        data=ms_df,
    ).fit(cov_type="cluster", cov_kwds={"groups": ms_df["incident_id"]})

    # Table A.15: Affected x severity = -36.5 pp (capped)
    assert model.params["affected:sev_cap"] == pytest.approx(-0.365, abs=1e-3)
