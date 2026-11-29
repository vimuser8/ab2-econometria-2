#!/usr/bin/env python3
"""H3: Short-run price-neutral liquidity impairment increases with exploit severity relative to pre-event TVL."""
import logging
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from core import data
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True,
)

logger = logging.getLogger(__name__)

def main():
    d = data.load_data()
    ms_df = d["matched_stack"].copy()
    ms_df["sev_cap"] = ms_df["severity_frac"].clip(upper=1)

    logger.info(f"Running OLS model for hypothesis 3...")
    model = smf.ols( 
    # caf_0_7_w: 1/99 winsorization pooled across affected and controls (paper's main specification)
    # Cluster by incident: rows in a stack share the same event window, so errors aren't independent.
        f"caf_0_7_w ~ affected + affected:sev_cap + log_pre_tvl + C(incident_id)", data=ms_df
    ).fit(cov_type="cluster", cov_kwds={"groups": ms_df["incident_id"]})

    print(model.summary())

if __name__=="__main__":
    main()
