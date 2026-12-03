"""Recursive 24-hour Validation evaluation for Practice 4.

This script is intentionally manual: it refits VAR, XGBoost and LSTM on Train
only, then evaluates non-overlapping 24-hour blocks from Validation. Test is not
read for metrics. Future weather is never taken from the actual future: every
model receives the shared seasonal-naive weather path (weather[t+h-24]).
"""

from __future__ import annotations

import argparse
import inspect
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import adfuller


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from forecast_utils import build_lstm_sequences, build_xgb_lag_features, regression_metrics, split_by_time  # noqa: E402


COLUMNS = ["load", "temperature", "humidity", "wind_speed"]
WEATHER_COLUMNS = ["temperature", "humidity", "wind_speed"]
HORIZON = 24


def configure_logging() -> tuple[logging.Logger, Path]:
    directory = PROJECT_ROOT / "run" / "final"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"step5_recursive_24h_{datetime.now():%Y%m%d_%H%M%S}.log"
    logger = logging.getLogger("practice4.step5.recursive")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(path, encoding="utf-8")):
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.info("Practice 4 - Step 5 recursive 24h run started")
    logger.info("Log file: %s", path)
    return logger, path


def load_splits():
    source = PROJECT_ROOT / "datasets" / "processed" / "electricity_load_weather_hourly.csv"
    frame = pd.read_csv(source, parse_dates=["time"]).set_index("time")
    if not frame.index.is_monotonic_increasing or frame.index.has_duplicates:
        raise ValueError("Input timestamps must be chronological and unique")
    if set(COLUMNS) - set(frame.columns):
        raise ValueError("Missing required columns")
    frame["load_observed"] = frame["load"].notna()
    frame["load"] = frame["load"].ffill()
    if frame[COLUMNS].isna().any().any():
        raise ValueError("Model input still contains missing values")
    return split_by_time(frame[COLUMNS + ["load_observed"]])


def scale_train_validation(train: pd.DataFrame, validation: pd.DataFrame):
    scaler = StandardScaler().fit(train[COLUMNS])
    def transform(part):
        return pd.DataFrame(scaler.transform(part[COLUMNS]), index=part.index, columns=COLUMNS)
    return scaler, transform(train), transform(validation)


def inverse_load(values, scaler):
    position = COLUMNS.index("load")
    return np.asarray(values, dtype=float) * scaler.scale_[position] + scaler.mean_[position]


def train_var(train_scaled: pd.DataFrame, logger):
    diff_columns = []
    for column in COLUMNS:
        p_value = adfuller(train_scaled[column], regression="c", autolag="AIC")[1]
        if p_value >= 0.05:
            diff_columns.append(column)
    transformed = train_scaled.copy()
    for column in diff_columns:
        transformed[column] = transformed[column].diff()
    transformed = transformed.dropna()
    selection = VAR(transformed).select_order(maxlags=48)
    selected = selection.selected_orders.get("bic")
    lag = int(selected) if selected is not None and int(selected) >= 1 else 1
    model = VAR(transformed).fit(lag)
    logger.info("VAR: lag=%d, diff_columns=%s, stable=%s", lag, diff_columns, bool(model.is_stable()))
    return model, diff_columns, lag


def train_xgboost(train_scaled: pd.DataFrame, train_observed: pd.Series, logger):
    from xgboost import XGBRegressor
    features, target = build_xgb_lag_features(train_scaled, columns=COLUMNS)
    mask = train_observed.reindex(features.index).to_numpy(dtype=bool)
    params = {
        "objective": "reg:squarederror", "eval_metric": "rmse", "max_depth": 7,
        "n_estimators": 997, "learning_rate": 0.05, "subsample": 0.8,
        "colsample_bytree": 0.8, "random_state": 42, "n_jobs": -1,
        "tree_method": "hist",
    }
    model = XGBRegressor(**params)
    model.fit(features.loc[mask], target.loc[mask], verbose=False)
    logger.info("XGBoost fit on %d observed Train rows", int(mask.sum()))
    return model


def train_lstm(train_scaled: pd.DataFrame, train_observed: pd.Series, epochs: int, logger):
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset
    torch.manual_seed(42)
    np.random.seed(42)
    torch.set_num_threads(1)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    x_train, y_train, index = build_lstm_sequences(train_scaled, columns=COLUMNS)
    mask = train_observed.reindex(index).to_numpy(dtype=bool)
    dataset = TensorDataset(
        torch.tensor(x_train[mask], dtype=torch.float32),
        torch.tensor(y_train[mask].reshape(-1, 1), dtype=torch.float32),
    )
    loader = DataLoader(dataset, batch_size=128, shuffle=False)
    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.first = nn.LSTM(4, 64, batch_first=True)
            self.second = nn.LSTM(64, 32, batch_first=True)
            self.output = nn.Linear(32, 1)
        def forward(self, value):
            value, _ = self.first(value)
            value, _ = self.second(value)
            return self.output(value[:, -1, :])
    model = Model().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    loss_fn = nn.MSELoss()
    for epoch in range(1, epochs + 1):
        model.train()
        total = 0.0
        for features, labels in loader:
            features, labels = features.to(device), labels.to(device)
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(features), labels)
            loss.backward()
            optimizer.step()
            total += loss.item() * len(features)
        logger.info("LSTM refit epoch=%d train_loss=%.6f", epoch, total / len(dataset))
    model.eval()
    return model, device


def xgb_feature_row(history: pd.DataFrame) -> pd.DataFrame:
    row = {}
    for column in COLUMNS:
        for lag in range(1, 25):
            row[f"{column}_lag_{lag}"] = history[column].iloc[-lag]
    past_load = history["load"]
    row["load_rolling_mean_6h"] = past_load.iloc[-6:].mean()
    row["load_rolling_std_24h"] = past_load.iloc[-24:].std()
    row["load_trend_24h"] = past_load.iloc[-1] - past_load.iloc[-25]
    return pd.DataFrame([row])


def weather_path(levels: pd.DataFrame, origin: pd.Timestamp) -> pd.DataFrame:
    timestamps = pd.date_range(origin + pd.Timedelta(hours=1), periods=HORIZON, freq="h")
    source = timestamps - pd.Timedelta(hours=24)
    path = levels.reindex(source)[WEATHER_COLUMNS].copy()
    if path.isna().any().any():
        raise ValueError("Seasonal-naive weather source is missing before forecast origin")
    path.index = timestamps
    return path


def recursive_var(model, diff_columns, history_levels, future_weather):
    levels = history_levels.copy()
    transformed = levels.copy()
    for column in diff_columns:
        transformed[column] = transformed[column].diff()
    transformed = transformed.dropna()
    predictions = []
    for timestamp, weather in future_weather.iterrows():
        forecast = np.asarray(model.forecast(transformed.to_numpy()[-model.k_ar:], steps=1)[0], dtype=float)
        previous = levels.iloc[-1]
        next_row = pd.Series(forecast, index=COLUMNS)
        for column in diff_columns:
            next_row[column] = previous[column] + forecast[COLUMNS.index(column)]
        next_row[WEATHER_COLUMNS] = weather
        predictions.append(next_row["load"])
        transformed_row = next_row.copy()
        for column in diff_columns:
            transformed_row[column] = next_row[column] - previous[column]
        levels.loc[timestamp, COLUMNS] = next_row[COLUMNS]
        transformed.loc[timestamp, COLUMNS] = transformed_row[COLUMNS]
    return np.asarray(predictions)


def recursive_xgb(model, history, future_weather):
    levels = history.copy()
    predictions = []
    for timestamp, weather in future_weather.iterrows():
        prediction = float(model.predict(xgb_feature_row(levels))[0])
        predictions.append(prediction)
        next_row = pd.Series({"load": prediction, **weather.to_dict()})
        levels.loc[timestamp, COLUMNS] = next_row[COLUMNS]
    return np.asarray(predictions)


def recursive_lstm(model, device, history, future_weather):
    import torch
    levels = history.copy()
    predictions = []
    for timestamp, weather in future_weather.iterrows():
        window = torch.tensor(levels[COLUMNS].tail(24).to_numpy(dtype=np.float32)[None, :, :], dtype=torch.float32).to(device)
        with torch.no_grad():
            prediction = float(model(window).squeeze().cpu().item())
        predictions.append(prediction)
        next_row = pd.Series({"load": prediction, **weather.to_dict()})
        levels.loc[timestamp, COLUMNS] = next_row[COLUMNS]
    return np.asarray(predictions)


def recursive_baseline(history_load, target_index, lag_hours):
    predictions = []
    values = history_load.copy()
    for timestamp in target_index:
        if lag_hours == 1:
            prediction = float(values.iloc[-1])
            values.loc[timestamp] = prediction
        else:
            source = timestamp - pd.Timedelta(hours=lag_hours)
            prediction = float(values.loc[source])
        predictions.append(prediction)
    return np.asarray(predictions)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--max-origins", type=int, default=None)
    args = parser.parse_args()
    logger, log_path = configure_logging()
    train, validation, _test = load_splits()
    scaler, train_scaled, validation_scaled = scale_train_validation(train, validation)
    var_model, diff_columns, var_lag = train_var(train_scaled, logger)
    xgb_model = train_xgboost(train_scaled, train["load_observed"], logger)
    lstm_model, device = train_lstm(train_scaled, train["load_observed"], args.epochs, logger)

    valid_origins = []
    for offset in range(0, len(validation) - HORIZON + 1, HORIZON):
        block = validation.iloc[offset : offset + HORIZON]
        if block["load_observed"].all():
            valid_origins.append(offset)
    if args.max_origins is not None:
        valid_origins = valid_origins[: args.max_origins]
    if not valid_origins:
        raise ValueError("No complete 24-hour Validation blocks are available")
    logger.info("Recursive blocks: %d, horizon=%d", len(valid_origins), HORIZON)

    all_levels = pd.concat([train_scaled, validation_scaled])
    output_rows = []
    load_position = COLUMNS.index("load")
    for block_number, offset in enumerate(valid_origins, start=1):
        origin = validation.index[offset] - pd.Timedelta(hours=1)
        target_block = validation.iloc[offset : offset + HORIZON]
        target_index = target_block.index
        history = all_levels.loc[:origin, COLUMNS]
        future_weather = weather_path(all_levels, origin)
        predictions = {
            "VAR": recursive_var(var_model, diff_columns, history, future_weather),
            "XGBoost": recursive_xgb(xgb_model, history, future_weather),
            "LSTM": recursive_lstm(lstm_model, device, history, future_weather),
            "Persistence": recursive_baseline(history["load"], target_index, 1),
            "Seasonal Naive 24h": recursive_baseline(history["load"], target_index, 24),
            "Seasonal Naive 168h": recursive_baseline(history["load"], target_index, 168),
        }
        # target_block is kept on the original load scale. Only model forecasts
        # need inverse scaling before metrics and CSV output.
        actual = target_block["load"].to_numpy(dtype=float)
        for name, predicted_scaled in predictions.items():
            forecast = inverse_load(predicted_scaled, scaler)
            for horizon, (timestamp, actual_value, forecast_value) in enumerate(zip(target_index, actual, forecast), start=1):
                output_rows.append({
                    "origin": origin, "block": block_number, "timestamp": timestamp,
                    "horizon": horizon, "model": name, "actual_load": actual_value,
                    "forecast_load": forecast_value, "error": actual_value - forecast_value,
                })
        if block_number % 25 == 0 or block_number == len(valid_origins):
            logger.info("Finished block %d/%d", block_number, len(valid_origins))

    predictions = pd.DataFrame(output_rows)
    metric_rows = []
    horizon_rows = []
    for name, group in predictions.groupby("model"):
        metric_rows.append({"Model": name, **regression_metrics(group.actual_load, group.forecast_load)})
        for horizon, by_horizon in group.groupby("horizon"):
            horizon_rows.append({"Model": name, "horizon": int(horizon), **regression_metrics(by_horizon.actual_load, by_horizon.forecast_load)})
    metrics = pd.DataFrame(metric_rows).sort_values("RMSE").reset_index(drop=True)
    horizon_metrics = pd.DataFrame(horizon_rows).sort_values(["Model", "horizon"])
    output = PROJECT_ROOT / "outputs" / "step5"
    output.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(output / "recursive_24h_predictions.csv", index=False)
    metrics.to_csv(output / "recursive_24h_metrics.csv", index=False)
    horizon_metrics.to_csv(output / "recursive_24h_metrics_by_horizon.csv", index=False)
    summary = {
        "status": "PASS", "test_metrics_calculated": False,
        "protocol": "recursive_24h_non_overlapping_validation_blocks",
        "weather_policy": "seasonal_naive_24h_shared_for_VAR_XGBoost_LSTM",
        "origins": len(valid_origins), "horizon": HORIZON,
        "var_lag_bic": var_lag, "var_diff_columns": diff_columns,
        "xgboost": {"max_depth": 7, "n_estimators": 997},
        "lstm_epochs": args.epochs, "log_file": str(log_path),
        "metrics": metrics.to_dict(orient="records"),
    }
    (output / "recursive_24h_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Recursive metrics: %s", metrics.to_dict(orient="records"))
    logger.info("Saved outputs under %s", output)
    logger.info("Step 5 recursive 24h run finished")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
