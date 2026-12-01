#!/usr/bin/env python3
"""H2: At 180 days, exploited protocols are less likely to recover and more likely to remain severely impaired than matched controls."""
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
    fca_df = d["flow_coverage_audit"].copy()

    logger.info(f"Running OLS models for hypothesis 2...")
    for y in ("recovered180", "severe180"):
        model = smf.ols(
            f"{y} ~ affected + log_pre_tvl + C(incident_id)", data=fca_df
        ).fit(cov_type="cluster", cov_kwds={"groups": fca_df["incident_id"]})

        # Uncomment the line below to see full results for each model.
        #print(model.summary())

        logger.info(
            "%s: n=%d coef=%.4f se=%.4f p=%.2g R²=%.4f Adj. R²=%.4f",
            y, fca_df["incident_id"].nunique(), model.params["affected"],
            model.bse["affected"], model.pvalues["affected"], model.rsquared,
            model.rsquared_adj
        )


if __name__=="__main__":
    main()
