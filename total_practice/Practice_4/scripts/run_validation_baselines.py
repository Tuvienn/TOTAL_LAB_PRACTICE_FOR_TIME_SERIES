"""Evaluate Practice 4 persistence and seasonal-naive baselines on Validation."""

from __future__ import annotations

import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from forecast_utils import regression_metrics, split_by_time, walk_forward_baseline  # noqa: E402


def configure_logging() -> tuple[logging.Logger, Path]:
    log_dir = PROJECT_ROOT / "run" / "final"
    log_dir.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = log_dir / f"validation_baselines_{run_id}.log"
    logger = logging.getLogger("practice4.validation_baselines")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(path, encoding="utf-8")):
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger, path


def main() -> int:
    logger, log_path = configure_logging()
    data_path = PROJECT_ROOT / "datasets" / "processed" / "electricity_load_weather_hourly.csv"
    frame = pd.read_csv(data_path, parse_dates=["time"]).set_index("time")
    if not frame.index.is_monotonic_increasing or frame.index.has_duplicates:
        raise ValueError("Input timestamps must be chronological and unique")
    frame["load_observed"] = frame["load"].notna()
    frame["load"] = frame["load"].ffill()
    train, validation, _test = split_by_time(frame[["load", "load_observed"]])
    specifications = {
        "Persistence": 1,
        "Seasonal Naive 24h": 24,
        "Seasonal Naive 168h": 168,
    }
    rows = []
    outputs = []
    mask = validation["load_observed"].to_numpy(dtype=bool)
    for name, lag in specifications.items():
        prediction = walk_forward_baseline(train["load"], validation["load"], lag_hours=lag)
        metrics = regression_metrics(validation.loc[mask, "load"], prediction.loc[mask])
        rows.append({"Model": name, "lag_hours": lag, **metrics})
        outputs.append(
            pd.DataFrame(
                {
                    "timestamp": validation.index,
                    "model": name,
                    "actual_load": validation["load"].to_numpy(),
                    "forecast_load": prediction.to_numpy(),
                    "target_observed": mask,
                    "error": validation["load"].to_numpy() - prediction.to_numpy(),
                }
            )
        )
        logger.info("%s: %s", name, metrics)
    output_dir = PROJECT_ROOT / "outputs" / "step3"
    output_dir.mkdir(parents=True, exist_ok=True)
    metrics = pd.DataFrame(rows).sort_values("RMSE").reset_index(drop=True)
    metrics.to_csv(output_dir / "baseline_validation_metrics.csv", index=False)
    pd.concat(outputs, ignore_index=True).to_csv(output_dir / "baseline_validation_predictions.csv", index=False)
    summary = {
        "status": "PASS",
        "test_metrics_calculated": False,
        "validation_rows": len(validation),
        "observed_validation_targets": int(mask.sum()),
        "metrics": metrics.to_dict(orient="records"),
        "log_file": str(log_path),
    }
    (output_dir / "baseline_validation_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    logger.info("Saved outputs under %s", output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
