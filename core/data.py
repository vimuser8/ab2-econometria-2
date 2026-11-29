from functools import lru_cache
import logging
import numpy as np
import pandas as pd
import json
import sys
import time
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    force=True,
)

logger = logging.getLogger(__name__)

DATA_PATH = Path(__file__).parent.parent / "data"
EVENT_PANEL_PATH = DATA_PATH / "event_panel_full.csv"
FLOW_COVERAGE_AUDIT_PATH = DATA_PATH / "flow_coverage_audit.csv"
MATCHED_STACK_PATH = DATA_PATH / "matched_stack_full.csv"
MATCHED_STACK_V2_PATH = DATA_PATH / "matched_stack_v2.csv"

@lru_cache(maxsize=None)
def load_data() -> dict[str, pd.DataFrame]:
    """Loads data."""
    logger.info("Loading CSV data...")
    ep_df = pd.read_csv(EVENT_PANEL_PATH) 
    ms_df = pd.read_csv(MATCHED_STACK_PATH)
    msv2_df = pd.read_csv(MATCHED_STACK_V2_PATH)
    fca_df = pd.read_csv(FLOW_COVERAGE_AUDIT_PATH)

    # Filtering for na and the article's 180-day window coverage rule.
    fca_df = fca_df[ (fca_df["flow_obs_share_180"] >= .5) & (fca_df["pnr180_raw"].notna()) ]

    return {
        "event_panel": ep_df,
        "flow_coverage_audit": fca_df,
        "matched_stack": ms_df,
        "matched_stack_v2": msv2_df,
    }

