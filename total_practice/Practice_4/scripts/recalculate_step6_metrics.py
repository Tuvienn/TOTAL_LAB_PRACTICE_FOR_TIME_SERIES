"""Recalculate Step 6 metrics from saved forecasts without refitting models.

Original missing load targets are excluded from one-step metrics.  This script
does not train, predict, or access the raw Test set beyond the saved columns in
the prediction CSV files.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def regression_metrics(actual: pd.Series, forecast: pd.Series) -> dict[str, float]:
    error = actual.to_numpy(dtype=float) - forecast.to_numpy(dtype=float)
    values = actual.to_numpy(dtype=float)
    return {
        "MAE": float(np.mean(np.abs(error))),
        "RMSE": float(np.sqrt(np.mean(error**2))),
        "MAPE (%)": float(np.mean(np.abs(error / values)) * 100),
    }


def make_metrics(predictions: pd.DataFrame, *, require_observed: bool) -> pd.DataFrame:
    rows = []
    for model, group in predictions.groupby("model", sort=False):
        usable = group[group["actual_load"].notna() & group["forecast_load"].notna()]
        if require_observed:
            if "load_observed" not in usable:
                raise ValueError("One-step prediction file has no load_observed column")
            usable = usable[usable["load_observed"].astype(bool)]
        if usable.empty:
            raise ValueError(f"No usable rows for {model}")
        rows.append({"Model": model, "n": len(usable), **regression_metrics(usable["actual_load"], usable["forecast_load"])})
    return pd.DataFrame(rows).sort_values("RMSE").reset_index(drop=True)


def configure_logging() -> logging.Logger:
    directory = PROJECT_ROOT / "run" / "final"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"step6_metrics_recalculation_{datetime.now():%Y%m%d_%H%M%S}.log"
    logger = logging.getLogger("practice4.step6.metrics_recalculation")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    for handler in (logging.StreamHandler(), logging.FileHandler(path, encoding="utf-8")):
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.info("Recalculating Step 6 metrics from existing prediction CSV files")
    logger.info("Log file: %s", path)
    return logger


def main() -> int:
    logger = configure_logging()
    output = PROJECT_ROOT / "outputs" / "step6"
    one_step = pd.read_csv(output / "one_step_test_predictions.csv")
    recursive = pd.read_csv(output / "recursive_24h_test_predictions.csv")
    one_step_metrics = make_metrics(one_step, require_observed=True)
    recursive_metrics = make_metrics(recursive, require_observed=False)
    one_step_metrics.to_csv(output / "one_step_test_metrics.csv", index=False)
    recursive_metrics.to_csv(output / "recursive_24h_test_metrics.csv", index=False)

    summary_path = output / "final_test_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary["metric_policy"] = {
        "one_step": "Only rows with load_observed=True are scored; forward-filled load is input only.",
        "recursive_24h": "Only 24-hour blocks with observed load targets are scored.",
    }
    summary["one_step_metrics"] = one_step_metrics.to_dict(orient="records")
    summary["recursive_24h_metrics"] = recursive_metrics.to_dict(orient="records")
    summary["metrics_recalculated_from_saved_forecasts"] = True
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("One-step metrics (observed targets only): %s", one_step_metrics.to_dict(orient="records"))
    logger.info("Recursive 24h metrics verified: %s", recursive_metrics.to_dict(orient="records"))
    logger.info("Updated metrics and summary under %s", output)
    logger.info("Step 6 metric recalculation finished; no model was refit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
