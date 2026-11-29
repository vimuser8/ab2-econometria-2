#!/usr/bin/env python3
"""H4: Average short-run price-neutral liquidity spillovers to matched peers are economically small."""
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

    msv2_df = d["matched_stack_v2"].copy()
    # Table A.6 (Appendix E) notes: "each group winsorized at 1/99" -> clip within affected/control, not pooled
    # Main regressions (H1, H3) use pooled 1/99 winsorization (the *_w columns); only A.6 is within group.
    msv2_df["y"] = msv2_df.groupby("affected")["caf_0_7"].transform(
        lambda s: s.clip(*s.quantile([.01, .99]))
    )

    peers = msv2_df[msv2_df["affected"] == 0]

    logger.info(f"Running OLS models for hypothesis 4...")
    for label, g in msv2_df.groupby("affected"):  # Also accounts for constract case (affected := 1).
        model = smf.ols("y ~ 1", data=g).fit(
            cov_type="cluster", cov_kwds={"groups": g["incident_id"]}
        )
        lo, hi = model.conf_int(alpha=0.10).loc["Intercept"]
        name = "affected" if label == 1 else "peers"
        logger.info(
            "%s mean=%.4f, 90%% CI=(%.4f, %.4f)", name, model.params["Intercept"], lo, hi
        )
        
        if label == 0:
            logger.info("peers equivalent within ±5pp: %s", lo > -0.05 and hi < 0.05)

if __name__=="__main__":
    main()
