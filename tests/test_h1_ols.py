import pytest
import statsmodels.formula.api as smf

from core import data


def test_h1_affected_coefficient_matches_table1():
    ms_df = data.load()["matched_stack"].copy()

    model = smf.ols(
        f"caf_0_7_w ~ affected + log_pre_tvl + C(incident_id)", data=ms_df,
    ).fit(cov_type="cluster", cov_kwds={"groups": ms_df["incident_id"]})
    
    # Table 1: -27.6 pp (expanded sample, CAF[0,7])
    assert model.params["affected"] == pytest.approx(-.276, abs=1e-3)  # 0.001 margin of tolerance
