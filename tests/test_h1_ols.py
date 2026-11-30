import pytest
import statsmodels.formula.api as smf

from core import data


@pytest.mark.parametrize(
    "sample_name, h, expected",
    [
        ("expanded", 7, -0.276),
        ("expanded", 30, -0.336),
        ("expanded", 90, -0.427),
        ("core", 7, -0.196),
        ("core", 30, -0.222),
        ("core", 90, -0.292),
    ],
)
def test_h1_affected_coefficient_across_samples(sample_name, h, expected):
    d = data.load()
    samples = {
        "expanded": d["matched_stack"],
        "core": d["matched_stack_v2"],
    }
    ms_df = samples[sample_name]

    if h == 90:
        # Table 1 notes: right-censored incidents dropped (133 -> 125, 78 -> 71)
        df = ms_df[ms_df["analytic90"]].copy()
        # Winsorize 1/99 within the day-90 sample
        df["y"] = df["caf_0_90"].clip(*df["caf_0_90"].quantile([0.01, 0.99]))
    else:
        # caf_0_{h}_w: 1/99 winsorization pooled across affected and controls
        df = ms_df.assign(y=ms_df[f"caf_0_{h}_w"])

    # Cluster by incident: rows in a stack share the same event window
    model = smf.ols(
        "y ~ affected + log_pre_tvl + C(incident_id)", data=df
    ).fit(cov_type="cluster", cov_kwds={"groups": df["incident_id"]})

    if expected is not None:
        assert model.params["affected"] == pytest.approx(expected, abs=1e-3)
