"""Train and evaluate the Practice 4 VAR model on Train/Validation only.

Run this script manually from the Practice_4 directory. It does not open Test.
All console output is written to run/final/ as well as shown in the terminal.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.api import VAR


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from forecast_utils import regression_metrics, split_by_time  # noqa: E402


COLUMNS = ["load", "temperature", "humidity", "wind_speed"]
ALPHA = 0.05


def configure_logging() -> tuple[logging.Logger, Path]:
    log_dir = PROJECT_ROOT / "run" / "final"
    log_dir.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = log_dir / f"step3_var_{run_id}.log"

    logger = logging.getLogger("practice4.step3.var")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    stream = logging.StreamHandler(sys.stdout)
    file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    stream.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    logger.addHandler(stream)
    logger.addHandler(file_handler)
    logger.info("Practice 4 - Step 3 VAR run started")
    logger.info("Project root: %s", PROJECT_ROOT)
    logger.info("Log file: %s", log_path)
    return logger, log_path


def load_data() -> pd.DataFrame:
    path = PROJECT_ROOT / "datasets" / "processed" / "electricity_load_weather_hourly.csv"
    frame = pd.read_csv(path, parse_dates=["time"])
    frame["time"] = pd.DatetimeIndex(frame["time"], name="time")
    frame = frame.set_index("time")
    if not frame.index.is_monotonic_increasing or frame.index.has_duplicates:
        raise ValueError("Input timestamps must be unique and chronological")
    missing = sorted(set(COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    if frame["load"].isna().all():
        raise ValueError("load contains no usable observations")
    frame["load_observed"] = frame["load"].notna()
    frame["load"] = frame["load"].ffill()
    if frame[COLUMNS].isna().any().any():
        raise ValueError("Model input still contains missing values")
    return frame


def adf_table(train_scaled: pd.DataFrame, logger: logging.Logger) -> tuple[pd.DataFrame, list[str]]:
    rows = []
    diff_columns = []
    for column in COLUMNS:
        statistic, p_value, used_lag, n_obs, critical, _ = adfuller(
            train_scaled[column], regression="c", autolag="AIC"
        )
        stationary = bool(p_value < ALPHA)
        if not stationary:
            diff_columns.append(column)
        rows.append(
            {
                "Feature": column,
                "ADF Statistic": float(statistic),
                "p-value": float(p_value),
                "Used Lags": int(used_lag),
                "Observations": int(n_obs),
                "Critical 5%": float(critical["5%"]),
                "Stationary at 5%": stationary,
            }
        )
        logger.info(
            "ADF %s: statistic=%.6f p=%.6g stationary=%s",
            column,
            statistic,
            p_value,
            stationary,
        )
    return pd.DataFrame(rows), diff_columns


def transform_for_var(levels: pd.DataFrame, diff_columns: list[str]) -> pd.DataFrame:
    transformed = levels[COLUMNS].copy()
    for column in diff_columns:
        transformed[column] = transformed[column].diff()
    return transformed.dropna()


def select_and_fit(train_scaled: pd.DataFrame, diff_columns: list[str], maxlags: int, logger: logging.Logger):
    train_var = transform_for_var(train_scaled, diff_columns)
    maxlags = min(maxlags, max(1, (len(train_var) - 1) // 5))
    selection = VAR(train_var).select_order(maxlags=maxlags)
    selected = selection.selected_orders.get("bic")
    lag_order = int(selected) if selected is not None and int(selected) >= 1 else 1
    model = VAR(train_var).fit(lag_order)
    logger.info("VAR fit: observations=%d lag=%d AIC=%.6f BIC=%.6f", len(train_var), lag_order, model.aic, model.bic)
    try:
        logger.info("VAR stability: %s", bool(model.is_stable()))
    except AttributeError:
        logger.warning("VAR stability method is unavailable in this statsmodels version")
    return model, train_var, selection, lag_order


def forecast_validation(
    model,
    train_scaled: pd.DataFrame,
    validation_scaled: pd.DataFrame,
    diff_columns: list[str],
    logger: logging.Logger,
) -> np.ndarray:
    history_levels = train_scaled[COLUMNS].copy()
    history_transformed = transform_for_var(history_levels, diff_columns)
    predictions = []
    for timestamp in validation_scaled.index:
        recent = history_transformed.to_numpy(dtype=float)[-model.k_ar :]
        forecast = np.asarray(model.forecast(recent, steps=1)[0], dtype=float)
        previous_levels = history_levels.iloc[-1]
        predicted_levels = forecast.copy()
        for column in diff_columns:
            index = COLUMNS.index(column)
            predicted_levels[index] = previous_levels[column] + forecast[index]
        predictions.append(predicted_levels[COLUMNS.index("load")])
        # One-step evaluation is allowed to use the actual vector after this
        # timestamp has passed. It is never used to create this timestamp's forecast.
        current_levels = validation_scaled.loc[timestamp, COLUMNS]
        history_levels.loc[timestamp, COLUMNS] = current_levels
        transformed_row = current_levels.copy()
        for column in diff_columns:
            transformed_row[column] = current_levels[column] - previous_levels[column]
        history_transformed.loc[timestamp, COLUMNS] = transformed_row[COLUMNS]
    logger.info("Generated %d one-step Validation forecasts", len(predictions))
    return np.asarray(predictions, dtype=float)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--maxlags", type=int, default=48)
    args = parser.parse_args()
    logger, log_path = configure_logging()

    frame = load_data()
    train, validation, _test = split_by_time(frame[COLUMNS + ["load_observed"]])
    scaler = StandardScaler().fit(train[COLUMNS])
    train_scaled = pd.DataFrame(
        scaler.transform(train[COLUMNS]), index=train.index, columns=COLUMNS
    )
    validation_scaled = pd.DataFrame(
        scaler.transform(validation[COLUMNS]), index=validation.index, columns=COLUMNS
    )
    logger.info("Split sizes: train=%d validation=%d test=%d", len(train), len(validation), len(_test))
    logger.info("Test is loaded only for split-size validation; no Test metric is calculated")

    adf_results, diff_columns = adf_table(train_scaled, logger)
    model, train_var, selection, lag_order = select_and_fit(
        train_scaled, diff_columns, args.maxlags, logger
    )
    predictions_scaled = forecast_validation(
        model, train_scaled, validation_scaled, diff_columns, logger
    )

    load_index = COLUMNS.index("load")
    predictions = predictions_scaled * scaler.scale_[load_index] + scaler.mean_[load_index]
    actual = validation["load"].to_numpy(dtype=float)
    observed = validation["load_observed"].to_numpy(dtype=bool)
    metrics = regression_metrics(actual[observed], predictions[observed])

    output_dir = PROJECT_ROOT / "outputs" / "step3"
    output_dir.mkdir(parents=True, exist_ok=True)
    adf_results.to_csv(output_dir / "var_adf.csv", index=False)
    pd.DataFrame(
        {
            "timestamp": validation.index,
            "actual_load": actual,
            "forecast_load": predictions,
            "error": actual - predictions,
            "target_observed": observed,
        }
    ).to_csv(output_dir / "var_validation_predictions.csv", index=False)
    summary = {
        "status": "PASS",
        "train_rows": len(train),
        "validation_rows": len(validation),
        "test_rows": len(_test),
        "test_metrics_calculated": False,
        "diff_columns": diff_columns,
        "selected_lag_bic": lag_order,
        "aic": float(model.aic),
        "bic": float(model.bic),
        "stable": bool(model.is_stable()) if hasattr(model, "is_stable") else None,
        "validation_metrics": metrics,
        "log_file": str(log_path),
        "scaler_fit_rows": len(train),
        "scaler_mean_load": float(scaler.mean_[load_index]),
        "scaler_scale_load": float(scaler.scale_[load_index]),
        "candidate_lags_bic": selection.selected_orders,
    }
    (output_dir / "var_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    logger.info("Validation metrics: %s", metrics)
    logger.info("Saved outputs under %s", output_dir)
    logger.info("Step 3 VAR run finished")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
