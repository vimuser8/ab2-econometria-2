from functools import cache
import logging
import pandas as pd
from pathlib import Path

logger = logging.getLogger(__name__)

DATA_PATH = Path(__file__).parent.parent / "data"

@cache
def load() -> dict[str, pd.DataFrame]:
    """Loads data."""
    logger.info("Loading CSV data...")
    ep_df = pd.read_csv(DATA_PATH / "event_panel_full.csv") 
    ms_df = pd.read_csv(DATA_PATH / "matched_stack_full.csv")
    msv2_df = pd.read_csv(DATA_PATH / "matched_stack_v2.csv")
    fca_df = pd.read_csv(DATA_PATH / "flow_coverage_audit.csv")

    # Filtering for na and the article's 180-day window coverage rule.
    raw_fca_count = len(fca_df)
    fca_df = fca_df[ (fca_df["flow_obs_share_180"] >= .5) & (fca_df["pnr180_raw"].notna()) ].copy()

    """The article notes: A protocol is recovered at PNR₁₈₀ ≥ 0.80, severely
    impaired at PNR₁₈₀ ≤ 0.20, and scarred otherwise."""
    fca_df["recovered180"] = (fca_df["pnr180_raw"] >= .8).astype(float)
    fca_df["severe180"] = (fca_df["pnr180_raw"] <= .2).astype(float)

    logger.info("flow_coverage_audit: kept %d of %d rows", len(fca_df), raw_fca_count)

    # Paper's main specification: severity capped at 1 (loss >= 100% of TVL)
    ms_df["sev_cap"] = ms_df["severity_frac"].clip(upper=1)

    # Table A.6 notes: each group winsorized at 1/99 within group, not pooled
    msv2_df["y"] = msv2_df.groupby("affected")["caf_0_7"].transform(
        lambda s: s.clip(*s.quantile([0.01, 0.99]))
    )    

    # Expected shapes from the replication (Table 1, Table 2, Table A.6).
    assert ms_df["incident_id"].nunique() == 133  # TODO These probably go to tests
    assert msv2_df["incident_id"].nunique() == 78
    assert (fca_df["affected"].sum(), (1 - fca_df["affected"]).sum()) == (136, 1586)

    return {
        "event_panel": ep_df,
        "flow_coverage_audit": fca_df,
        "matched_stack": ms_df,
        "matched_stack_v2": msv2_df,
    }

