#!/usr/bin/env python3
"""H1: Following an exploit, affected protocols experience more negative price-neutral liquidity changes than matched non-exploited
protocols."""
import logging
import numpy as np
import pandas as pd
import statsmodels.api as sm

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
    incident_dummies = pd.get_dummies(
        ms_df["incident_id"], drop_first=True, dtype=float
    )

    X = pd.DataFrame(
        {
            "affected": ms_df["affected"],
            "log_pre_tvl": ms_df["log_pre_tvl"]
        },
    )
    X = pd.concat([X, incident_dummies], axis=1)  # Adding incident dummies for control.
    X = sm.add_constant(X)
    y = ms_df["caf_0_7_w"]

    logger.info(f"Running OLS model for hypothesis 1...")
    # Cluster by incident: rows in a stack share the same event window, so errors aren't independent.
    model = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": ms_df["incident_id"]})
    print(model.summary())

if __name__=="__main__":
    main()
