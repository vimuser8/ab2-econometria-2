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
    fca_raw_df = pd.read_csv(DATA_PATH / "flow_coverage_audit.csv")

    # Filtering for na and the article's 180-day window coverage rule.
    fca_df = fca_raw_df[ (fca_raw_df["flow_obs_share_180"] >= .5) & (fca_raw_df["pnr180_raw"].notna()) ].copy()
    logger.info("flow_coverage_audit: kept %d of %d rows", len(fca_df), len(fca_raw_df))

    # Expected shapes from the replication (Table 1, Table 2, Table A.6).
    assert ms_df["incident_id"].nunique() == 133
    assert msv2_df["incident_id"].nunique() == 78
    assert (fca_df["affected"].sum(), (1 - fca_df["affected"]).sum()) == (136, 1586)

    return {
        "event_panel": ep_df,
        "flow_coverage_audit": fca_df,
        "flow_coverage_audit_raw": fca_raw_df,
        "matched_stack": ms_df,
        "matched_stack_v2": msv2_df,
    }

