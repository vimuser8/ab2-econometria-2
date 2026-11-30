import pytest
import statsmodels.formula.api as smf

from core import data


def test_h4_peer_mean_matches_table_a6():
    msv2_df = data.load()["matched_stack_v2"].copy()  # core sample

    peers = msv2_df[msv2_df["affected"] == 0]
    model = smf.ols("y ~ 1", data=peers).fit(
        cov_type="cluster", cov_kwds={"groups": peers["incident_id"]}
    )
    lo, hi = model.conf_int(alpha=0.10).loc["Intercept"]

    # Table A.6: peers -2.4% [-3.10, -1.71], affected -23.4%
    assert model.params["Intercept"] == pytest.approx(-0.024, abs=1e-3)
    assert (lo, hi) == pytest.approx((-0.0310, -0.0171), abs=5e-4)
    assert msv2_df.loc[msv2_df["affected"] == 1, "y"].mean() == pytest.approx(-0.234, abs=1e-3)

    # Equivalence within the pre-specified ±5 pp band
    assert lo > -0.05 and hi < 0.05
