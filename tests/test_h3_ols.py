import pytest
import statsmodels.formula.api as smf

from core import data


@pytest.mark.parametrize(
    "interaction, expected",
    [
        ("affected:sev_cap", -0.365),
        # Add expected coefficients for the other severity specs if asserting:
        ("affected:log_sev", None),
        ("affected:severity_frac", None),
    ],
)
def test_h3_severity_interaction_matches_table_a15(interaction, expected):
    d = data.load()
    ms_df = d["matched_stack"].copy()

    # caf_0_7_w: 1/99 winsorization pooled across affected and controls
    # Cluster by incident: rows in a stack share the same event window
    model = smf.ols(
        f"caf_0_7_w ~ affected + {interaction} + log_pre_tvl + C(incident_id)",
        data=ms_df,
    ).fit(cov_type="cluster", cov_kwds={"groups": ms_df["incident_id"]})

    if expected is not None:
        assert model.params[interaction] == pytest.approx(expected, abs=1e-3)
