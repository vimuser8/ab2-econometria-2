#!/usr/bin/env python3
"""H2: At 180 days, exploited protocols are less likely to recover and more likely to remain severely impaired than matched controls."""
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
    fca_df = d["flow_coverage_audit"].copy()

    incident_dummies = pd.get_dummies(
        fca_df["incident_id"], drop_first=True, dtype=float
    )

    """A protocol is recovered at PNR₁₈₀ ≥ 0.80, severely impaired at
    PNR₁₈₀ ≤ 0.20, and scarred otherwise."""
    fca_df["recovered180"] = (fca_df["pnr180_raw"] >= .8).astype(float)
    fca_df["severe180"] = (fca_df["pnr180_raw"] <= .2).astype(float)

    X = pd.DataFrame(
        {
            "affected": fca_df["affected"],
            "log_pre_tvl": fca_df["log_pre_tvl"],
        },
    )
    X = pd.concat([X, incident_dummies], axis=1)  # Adding incident dummies for control.
    X = sm.add_constant(X)

    logger.info(f"Running OLS model for Hypothesis 2...")
    for col in ("recovered180", "severe180"):
        y = fca_df[col]    

        model = sm.OLS(y, X).fit(
            cov_type="cluster", cov_kwds={"groups": fca_df["incident_id"]}
        )

        print(model.summary())


if __name__=="__main__":
    main()
