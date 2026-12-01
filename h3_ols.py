#!/usr/bin/env python3
"""H3: Short-run price-neutral liquidity impairment increases with exploit severity relative to pre-event TVL."""
import logging
import statsmodels.formula.api as smf

from core import data


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True,
)

logger = logging.getLogger(__name__)

def main():
    d = data.load()
    ms_df = d["matched_stack"].copy()

    logger.info(f"Running OLS models for hypothesis 3...")

    for X in ("affected:sev_cap", "affected:log_sev", "affected:severity_frac"):
        model = smf.ols( 
        # caf_0_7_w: 1/99 winsorization pooled across affected and controls (paper's main specification)
        # Cluster by incident: rows in a stack share the same event window, so errors aren't independent.
            f"caf_0_7_w ~ affected + {X} + log_pre_tvl + C(incident_id)", data=ms_df
        ).fit(cov_type="cluster", cov_kwds={"groups": ms_df["incident_id"]})

        # Uncomment the line below to see full results for each model.
        #print(model.summary())
    
        logger.info(
            "%s: n=%d coef=%.4f se=%.4f p=%.2g R²=%.4f Adj. R²=%.4f",
            X, ms_df["incident_id"].nunique(), model.params[X],
            model.bse[X], model.pvalues[X], model.rsquared,
            model.rsquared_adj
        )


if __name__=="__main__":
    main()
