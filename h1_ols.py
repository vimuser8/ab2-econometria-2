#!/usr/bin/env python3
"""H1: Following an exploit, affected protocols experience more negative price-neutral liquidity changes than matched non-exploited
protocols."""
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
    samples = {"expanded": d["matched_stack"], "core": d["matched_stack_v2"]}

    logger.info("Running OLS models for hypothesis 1...")
    for name, ms_df in samples.items():
        for h in (7, 30, 90):
            if h == 90:
                # Table 1 notes: right-censored incidents dropped (133 -> 125, 78 -> 71)
                df = ms_df[ms_df["analytic90"]].copy()
                # Winsorize 1/99 within the day-90 sample (reproduces core -29.2)
                df["y"] = df["caf_0_90"].clip(*df["caf_0_90"].quantile([0.01, 0.99]))
            else:
                 # caf_0_{h}_w: 1/99 winsorization pooled across affected and controls 
                df = ms_df.assign(y=ms_df[f"caf_0_{h}_w"])

            # Cluster by incident: rows in a stack share the same event window
            model = smf.ols(
                "y ~ affected + log_pre_tvl + C(incident_id)", data=df
            ).fit(cov_type="cluster", cov_kwds={"groups": df["incident_id"]})

            # Uncomment the line below to see full results for each model.
            #print(model.summary())
    
            logger.info(
                "%s CAF[0,%d]: n=%d coef=%.4f se=%.4f p=%.2g R²=%.4f Adj. R²=%.4f",
                name, h, df["incident_id"].nunique(), model.params["affected"],
                model.bse["affected"], model.pvalues["affected"], model.rsquared, model.rsquared_adj
            )


if __name__=="__main__":
    main()
