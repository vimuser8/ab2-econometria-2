import pytest
import statsmodels.formula.api as smf

from core import data


def test_h2_day180_risk_differences():
    fca_df = data.load()["flow_coverage_audit"].copy()

    # Table 2: 136 affected incidents, 1,586 coverage-qualified controls
    assert fca_df["affected"].sum() == 136
    assert (1 - fca_df["affected"]).sum() == 1586

    # Table A.15 / Section 4.3: severe +28.1 pp, recovered -35.7 pp
    expected = {"severe180": 0.281, "recovered180": -0.357}
    
    for y, beta in expected.items():
        model = smf.ols(
            f"{y} ~ affected + log_pre_tvl + C(incident_id)", data=fca_df
        ).fit(cov_type="cluster", cov_kwds={"groups": fca_df["incident_id"]})

        assert model.params["affected"] == pytest.approx(beta, abs=1e-3)
