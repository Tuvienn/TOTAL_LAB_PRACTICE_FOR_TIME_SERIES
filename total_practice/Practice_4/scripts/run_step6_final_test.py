"""Final Test evaluation for Practice 4.

Run this manually only after the Validation-based model decision is accepted.
The script refits fixed configurations on Train + Validation and evaluates Test
once.  It never tunes hyperparameters or uses Test during fitting.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.api import VAR


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"
SCRIPTS = PROJECT_ROOT / "scripts"
for directory in (SRC, SCRIPTS):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

from forecast_utils import regression_metrics  # noqa: E402
from run_step5_recursive_24h import (  # noqa: E402
    COLUMNS,
    HORIZON,
    WEATHER_COLUMNS,
    inverse_load,
    load_splits,
    recursive_baseline,
    recursive_lstm,
    recursive_var,
    recursive_xgb,
    scale_train_validation,
    train_lstm,
    train_xgboost,
    weather_path,
    xgb_feature_row,
)


VAR_LAG = 26
LSTM_EPOCHS = 12
MODEL_ORDER = ["XGBoost", "VAR", "LSTM", "Persistence", "Seasonal Naive 24h", "Seasonal Naive 168h"]


def configure_logging() -> tuple[logging.Logger, Path]:
    directory = PROJECT_ROOT / "run" / "final"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"step6_final_test_{datetime.now():%Y%m%d_%H%M%S}.log"
    logger = logging.getLogger("practice4.step6.final_test")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(path, encoding="utf-8")):
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.info("Practice 4 - Step 6 final Test run started")
    logger.info("Log file: %s", path)
    return logger, path


def fit_var_fixed(development_scaled: pd.DataFrame, logger):
    """Fit the Validation-selected VAR specification without re-selecting lag."""

    model = VAR(development_scaled[COLUMNS]).fit(VAR_LAG)
    logger.info("VAR refit: lag=%d, diff_columns=[], stable=%s", VAR_LAG, bool(model.is_stable()))
    return model


def one_step_predictions(
    development_scaled: pd.DataFrame,
    test_scaled: pd.DataFrame,
    var_model,
    xgb_model,
    lstm_model,
    device,
    scaler,
) -> pd.DataFrame:
    """Forecast each Test hour before its values are added to history."""

    var_history = development_scaled[COLUMNS].copy()
    xgb_history = development_scaled[COLUMNS].copy()
    lstm_history = development_scaled[COLUMNS].copy()
    rows = []
    for timestamp, observed_row in test_scaled[COLUMNS].iterrows():
        var_forecast = float(var_model.forecast(var_history.to_numpy()[-VAR_LAG:], steps=1)[0, 0])
        xgb_forecast = float(xgb_model.predict(xgb_feature_row(xgb_history))[0])
        import torch
        window = torch.tensor(
            lstm_history[COLUMNS].tail(24).to_numpy(dtype=np.float32)[None, :, :], dtype=torch.float32
        ).to(device)
        with torch.no_grad():
            lstm_forecast = float(lstm_model(window).squeeze().cpu().item())
        for name, predicted_scaled in (("VAR", var_forecast), ("XGBoost", xgb_forecast), ("LSTM", lstm_forecast)):
            rows.append({"timestamp": timestamp, "model": name, "forecast_load": inverse_load([predicted_scaled], scaler)[0]})
        # These values become known only after making the forecast at timestamp.
        var_history.loc[timestamp, COLUMNS] = observed_row
        xgb_history.loc[timestamp, COLUMNS] = observed_row
        lstm_history.loc[timestamp, COLUMNS] = observed_row
    return pd.DataFrame(rows)


def add_one_step_baselines(predictions: pd.DataFrame, development: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    rows = []
    available = development["load"].copy()
    for timestamp, actual in test["load"].items():
        for name, lag in (("Persistence", 1), ("Seasonal Naive 24h", 24), ("Seasonal Naive 168h", 168)):
            source = timestamp - pd.Timedelta(hours=lag)
            rows.append({"timestamp": timestamp, "model": name, "forecast_load": available.get(source, np.nan)})
        if pd.notna(actual):
            available.loc[timestamp] = float(actual)
    return pd.concat([predictions, pd.DataFrame(rows)], ignore_index=True)


def metrics_table(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, group in predictions.groupby("model", sort=False):
        observed = group["load_observed"].astype(bool) if "load_observed" in group else pd.Series(True, index=group.index)
        usable = group[group["actual_load"].notna() & group["forecast_load"].notna() & observed]
        rows.append({"Model": name, "n": len(usable), **regression_metrics(usable.actual_load, usable.forecast_load)})
    return pd.DataFrame(rows).sort_values("RMSE").reset_index(drop=True)


def recursive_predictions(
    development_scaled: pd.DataFrame,
    test_scaled: pd.DataFrame,
    test: pd.DataFrame,
    var_model,
    xgb_model,
    lstm_model,
    device,
    scaler,
    logger,
) -> pd.DataFrame:
    all_levels = pd.concat([development_scaled, test_scaled])
    origins = []
    for offset in range(0, len(test) - HORIZON + 1, HORIZON):
        if test.iloc[offset : offset + HORIZON]["load_observed"].all():
            origins.append(offset)
    if not origins:
        raise ValueError("No complete 24-hour Test blocks are available")
    logger.info("Recursive Test blocks: %d, horizon=%d", len(origins), HORIZON)
    rows = []
    for block_number, offset in enumerate(origins, start=1):
        target_block = test.iloc[offset : offset + HORIZON]
        target_index = target_block.index
        origin = target_index[0] - pd.Timedelta(hours=1)
        history = all_levels.loc[:origin, COLUMNS]
        future_weather = weather_path(all_levels, origin)
        forecasts = {
            "VAR": recursive_var(var_model, [], history, future_weather),
            "XGBoost": recursive_xgb(xgb_model, history, future_weather),
            "LSTM": recursive_lstm(lstm_model, device, history, future_weather),
            "Persistence": recursive_baseline(history["load"], target_index, 1),
            "Seasonal Naive 24h": recursive_baseline(history["load"], target_index, 24),
            "Seasonal Naive 168h": recursive_baseline(history["load"], target_index, 168),
        }
        actual = target_block["load"].to_numpy(dtype=float)
        for name, scaled_forecast in forecasts.items():
            forecast = inverse_load(scaled_forecast, scaler)
            for horizon, (timestamp, actual_value, forecast_value) in enumerate(zip(target_index, actual, forecast), start=1):
                rows.append({
                    "origin": origin, "block": block_number, "timestamp": timestamp,
                    "horizon": horizon, "model": name, "actual_load": actual_value,
                    "forecast_load": forecast_value, "error": actual_value - forecast_value,
                })
        if block_number % 25 == 0 or block_number == len(origins):
            logger.info("Finished recursive Test block %d/%d", block_number, len(origins))
    return pd.DataFrame(rows)


def main() -> int:
    logger, log_path = configure_logging()
    train, validation, test = load_splits()
    development = pd.concat([train, validation])
    scaler, development_scaled, test_scaled = scale_train_validation(development, test)
    logger.info("Refit data: Train + Validation (%d rows); Test (%d rows)", len(development), len(test))
    logger.info("Fixed configurations: VAR lag=%d; XGBoost 997 trees/depth 7; LSTM %d epochs", VAR_LAG, LSTM_EPOCHS)

    var_model = fit_var_fixed(development_scaled, logger)
    xgb_model = train_xgboost(development_scaled, development["load_observed"], logger)
    lstm_model, device = train_lstm(development_scaled, development["load_observed"], LSTM_EPOCHS, logger)

    one_step = one_step_predictions(development_scaled, test_scaled, var_model, xgb_model, lstm_model, device, scaler)
    one_step = add_one_step_baselines(one_step, development, test)
    one_step = one_step.merge(test[["load", "load_observed"]], left_on="timestamp", right_index=True, how="left")
    one_step = one_step.rename(columns={"load": "actual_load"})
    one_step["error"] = one_step["actual_load"] - one_step["forecast_load"]
    one_step_metrics = metrics_table(one_step)

    recursive = recursive_predictions(
        development_scaled, test_scaled, test, var_model, xgb_model, lstm_model, device, scaler, logger
    )
    recursive_metrics = metrics_table(recursive)
    recursive_horizon = pd.DataFrame([
        {"Model": name, "horizon": int(horizon), "n": len(group), **regression_metrics(group.actual_load, group.forecast_load)}
        for (name, horizon), group in recursive.groupby(["model", "horizon"])
    ]).sort_values(["Model", "horizon"])

    output = PROJECT_ROOT / "outputs" / "step6"
    output.mkdir(parents=True, exist_ok=True)
    one_step.to_csv(output / "one_step_test_predictions.csv", index=False)
    one_step_metrics.to_csv(output / "one_step_test_metrics.csv", index=False)
    recursive.to_csv(output / "recursive_24h_test_predictions.csv", index=False)
    recursive_metrics.to_csv(output / "recursive_24h_test_metrics.csv", index=False)
    recursive_horizon.to_csv(output / "recursive_24h_test_metrics_by_horizon.csv", index=False)
    summary = {
        "status": "PASS",
        "selection_source": "Validation only; XGBoost selected before Test",
        "refit_data": "Train + Validation",
        "test_used_once": True,
        "weather_policy": "seasonal_naive_24h_shared_for_recursive_VAR_XGBoost_LSTM",
        "fixed_configuration": {"var_lag": VAR_LAG, "var_diff_columns": [], "xgboost": {"max_depth": 7, "n_estimators": 997}, "lstm_epochs": LSTM_EPOCHS},
        "log_file": str(log_path),
        "one_step_metrics": one_step_metrics.to_dict(orient="records"),
        "recursive_24h_metrics": recursive_metrics.to_dict(orient="records"),
    }
    (output / "final_test_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("One-step Test metrics: %s", one_step_metrics.to_dict(orient="records"))
    logger.info("Recursive 24h Test metrics: %s", recursive_metrics.to_dict(orient="records"))
    logger.info("Saved outputs under %s", output)
    logger.info("Step 6 final Test run finished")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
