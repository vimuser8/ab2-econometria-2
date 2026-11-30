import pytest
import statsmodels.formula.api as smf

from core import data

@pytest.mark.parametrize(
    "y, expected",
    [("severe180", 0.281), ("recovered180", -0.357)],
)
def test_h2_day180_risk_differences(y, expected):
    d = data.load()
    fca_df = d["flow_coverage_audit"].copy()

    # Table A.15 / Section 4.3: severe +28.1 pp, recovered -35.7 pp
    model = smf.ols(
        f"{y} ~ affected + log_pre_tvl + C(incident_id)", data=fca_df
    ).fit(cov_type="cluster", cov_kwds={"groups": fca_df["incident_id"]})

    assert model.params["affected"] == pytest.approx(expected, abs=1e-3)
