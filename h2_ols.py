#!/usr/bin/env python3
"""H2: At 180 days, exploited protocols are less likely to recover and more likely to remain severely impaired than matched controls."""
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
    d = data.load()
    fca_df = d["flow_coverage_audit"].copy()

    """The article notes: A protocol is recovered at PNR₁₈₀ ≥ 0.80, severely
    impaired at PNR₁₈₀ ≤ 0.20, and scarred otherwise."""
    fca_df["recovered180"] = (fca_df["pnr180_raw"] >= .8).astype(float)
    fca_df["severe180"] = (fca_df["pnr180_raw"] <= .2).astype(float)

    logger.info(f"Running OLS models for Hypothesis 2...")
    for y in ("recovered180", "severe180"):
        model = smf.ols(
            f"{y} ~ affected + log_pre_tvl + C(incident_id)", data=fca_df
        ).fit(cov_type="cluster", cov_kwds={"groups": fca_df["incident_id"]})

        print(model.summary())


if __name__=="__main__":
    main()
