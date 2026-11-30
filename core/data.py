from functools import cache
import logging
import numpy as np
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
    fca_df = pd.read_csv(DATA_PATH / "flow_coverage_audit.csv")

    # Exclude missing PNR180 and enforce >=50% observed flow days in [0,180] (Appendix H / Table A.17)
    raw_fca_count = len(fca_df)
    fca_df = fca_df[(fca_df["flow_obs_share_180"] >= 0.5) & (fca_df["pnr180_raw"].notna())]

    # 180-day price-neutral states: recovered (PNR180 >= 0.80) vs. severely impaired (PNR180 <= 0.20)
    fca_df["recovered180"] = (fca_df["pnr180_raw"] >= 0.8).astype(float)
    fca_df["severe180"] = (fca_df["pnr180_raw"] <= 0.2).astype(float)

    logger.info("flow_coverage_audit: kept %d of %d rows", len(fca_df), raw_fca_count)

    # Severity capped at 1.0 (loss >= 100% of pre-event TVL); Table A.15 also tests log1p and raw
    ms_df["sev_cap"] = ms_df["severity_frac"].clip(upper=1)
    ms_df["log_sev"] = np.log1p(ms_df["severity_frac"])  # ln(1 + Loss / TVL_{-1}) per Table A.8 & A.15

    # Table 1 notes: 8 of 133 expanded incidents right-censored before day 90 (June 28, 2026 snapshot) -> 125
    completed_90 = ep_df.loc[ep_df["analytic90"], "incident_id"]
    ms_df["analytic90"] = ms_df["incident_id"].isin(completed_90)

    # Core sample (matched_stack_v2): 7 of 78 incidents right-censored before day 90 -> 71 complete
    msv2_df["analytic90"] = msv2_df["incident_id"].isin(completed_90)

    # Table A.6 notes: CAF[0,7] winsorized at 1/99 within each arm (affected vs. matched controls)
    msv2_df["y"] = msv2_df.groupby("affected")["caf_0_7"].transform(
        lambda s: s.clip(*s.quantile([0.01, 0.99]))
    )

    return {
        "event_panel": ep_df,
        "flow_coverage_audit": fca_df,
        "matched_stack": ms_df,
        "matched_stack_v2": msv2_df,
    }
