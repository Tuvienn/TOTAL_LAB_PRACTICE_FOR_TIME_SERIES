"""Train XGBoost and LSTM for Practice 4 on Train/Validation only.

Run manually. This script does not calculate Test metrics or select a final model.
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


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC = PROJECT_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from forecast_utils import (  # noqa: E402
    build_lstm_sequences,
    build_xgb_lag_features,
    regression_metrics,
    split_by_time,
)


COLUMNS = ["load", "temperature", "humidity", "wind_speed"]


def configure_logging() -> tuple[logging.Logger, Path]:
    log_dir = PROJECT_ROOT / "run" / "final"
    log_dir.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = log_dir / f"step4_ml_{run_id}.log"
    logger = logging.getLogger("practice4.step4.ml")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(log_path, encoding="utf-8")):
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.info("Practice 4 - Step 4 ML run started")
    logger.info("Log file: %s", log_path)
    return logger, log_path


def load_and_split() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    path = PROJECT_ROOT / "datasets" / "processed" / "electricity_load_weather_hourly.csv"
    frame = pd.read_csv(path, parse_dates=["time"]).set_index("time")
    if not frame.index.is_monotonic_increasing or frame.index.has_duplicates:
        raise ValueError("Input timestamps must be unique and chronological")
    if sorted(set(COLUMNS) - set(frame.columns)):
        raise ValueError("Processed data is missing a required model column")
    frame["load_observed"] = frame["load"].notna()
    frame["load"] = frame["load"].ffill()
    if frame[COLUMNS].isna().any().any():
        raise ValueError("Model input contains missing values")
    return split_by_time(frame[COLUMNS + ["load_observed"]])


def scale_train_validation(train: pd.DataFrame, validation: pd.DataFrame):
    scaler = StandardScaler().fit(train[COLUMNS])
    train_scaled = pd.DataFrame(scaler.transform(train[COLUMNS]), index=train.index, columns=COLUMNS)
    validation_scaled = pd.DataFrame(
        scaler.transform(validation[COLUMNS]), index=validation.index, columns=COLUMNS
    )
    return scaler, train_scaled, validation_scaled


def inverse_load(values: np.ndarray, scaler: StandardScaler) -> np.ndarray:
    position = COLUMNS.index("load")
    return np.asarray(values, dtype=float) * scaler.scale_[position] + scaler.mean_[position]


def observed_metrics(actual_scaled, predicted_scaled, observed, scaler: StandardScaler) -> dict[str, float]:
    mask = np.asarray(observed, dtype=bool)
    return regression_metrics(
        inverse_load(np.asarray(actual_scaled)[mask], scaler),
        inverse_load(np.asarray(predicted_scaled)[mask], scaler),
    )


def train_xgboost(train_scaled, validation_scaled, observed_train, observed_validation, scaler, logger):
    from xgboost import XGBRegressor

    x_train, y_train = build_xgb_lag_features(train_scaled, columns=COLUMNS)
    x_val, y_val = build_xgb_lag_features(validation_scaled, history=train_scaled, columns=COLUMNS)
    train_observed = observed_train.reindex(x_train.index).to_numpy(dtype=bool)
    val_observed = observed_validation.reindex(x_val.index).to_numpy(dtype=bool)
    x_train, y_train = x_train.loc[train_observed], y_train.loc[train_observed]
    x_val_observed, y_val_observed = x_val.loc[val_observed], y_val.loc[val_observed]
    configs = [(3, 500), (3, 1000), (5, 500), (5, 1000), (7, 500), (7, 1000)]
    supports_fit_early_stopping = "early_stopping_rounds" in inspect.signature(XGBRegressor.fit).parameters
    rows = []
    best_model = None
    best_row = None
    for max_depth, n_estimators in configs:
        params = {
            "objective": "reg:squarederror",
            "eval_metric": "rmse",
            "max_depth": max_depth,
            "n_estimators": n_estimators,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "random_state": 42,
            "n_jobs": -1,
            "tree_method": "hist",
        }
        if supports_fit_early_stopping:
            model = XGBRegressor(**params)
            model.fit(x_train, y_train, eval_set=[(x_val_observed, y_val_observed)], early_stopping_rounds=50, verbose=False)
        else:
            model = XGBRegressor(**params, early_stopping_rounds=50)
            model.fit(x_train, y_train, eval_set=[(x_val_observed, y_val_observed)], verbose=False)
        predicted = model.predict(x_val)
        metrics = observed_metrics(y_val.to_numpy(), predicted, val_observed, scaler)
        row = {
            "max_depth": max_depth,
            "n_estimators": n_estimators,
            "best_iteration": int(getattr(model, "best_iteration", n_estimators - 1)),
            **metrics,
        }
        rows.append(row)
        logger.info("XGBoost %s", row)
        if best_row is None or row["RMSE"] < best_row["RMSE"]:
            best_model, best_row = model, row
    return best_model, best_row, pd.DataFrame(rows).sort_values("RMSE"), x_val, y_val, val_observed


def train_lstm(train_scaled, validation_scaled, observed_train, observed_validation, scaler, epochs, logger):
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset

    torch.manual_seed(42)
    np.random.seed(42)
    torch.set_num_threads(1)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    x_train, y_train, train_index = build_lstm_sequences(train_scaled, columns=COLUMNS)
    x_val, y_val, val_index = build_lstm_sequences(validation_scaled, history=train_scaled, columns=COLUMNS)
    train_observed = observed_train.reindex(train_index).to_numpy(dtype=bool)
    val_observed = observed_validation.reindex(val_index).to_numpy(dtype=bool)
    train_dataset = TensorDataset(
        torch.tensor(x_train[train_observed], dtype=torch.float32),
        torch.tensor(y_train[train_observed].reshape(-1, 1), dtype=torch.float32),
    )
    loader = DataLoader(train_dataset, batch_size=128, shuffle=False)

    class ElectricityLSTM(nn.Module):
        def __init__(self):
            super().__init__()
            self.first = nn.LSTM(input_size=len(COLUMNS), hidden_size=64, batch_first=True)
            self.second = nn.LSTM(input_size=64, hidden_size=32, batch_first=True)
            self.output = nn.Linear(32, 1)

        def forward(self, value):
            value, _ = self.first(value)
            value, _ = self.second(value)
            return self.output(value[:, -1, :])

    model = ElectricityLSTM().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    loss_fn = nn.MSELoss()
    patience, waits, best_loss, best_state = 6, 0, float("inf"), None
    history = []
    x_val_tensor = torch.tensor(x_val, dtype=torch.float32).to(device)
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
        model.eval()
        with torch.no_grad():
            val_prediction = model(x_val_tensor).squeeze(-1).cpu().numpy()
        val_loss = float(np.mean((val_prediction[val_observed] - y_val[val_observed]) ** 2))
        history.append({"epoch": epoch, "train_loss": total / len(train_dataset), "validation_loss": val_loss})
        logger.info("LSTM epoch=%d train_loss=%.6f validation_loss=%.6f", epoch, history[-1]["train_loss"], val_loss)
        if val_loss < best_loss:
            best_loss, waits = val_loss, 0
            best_state = {name: value.detach().cpu().clone() for name, value in model.state_dict().items()}
        else:
            waits += 1
            if waits >= patience:
                logger.info("LSTM early stopping at epoch %d", epoch)
                break
    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        predicted = model(x_val_tensor).squeeze(-1).cpu().numpy()
    metrics = observed_metrics(y_val, predicted, val_observed, scaler)
    return model, metrics, pd.DataFrame(history), pd.Series(predicted, index=val_index), val_observed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=30)
    args = parser.parse_args()
    logger, log_path = configure_logging()
    train, validation, _test = load_and_split()
    scaler, train_scaled, validation_scaled = scale_train_validation(train, validation)
    observed_validation = validation["load_observed"]
    logger.info("Split sizes: train=%d validation=%d test=%d", len(train), len(validation), len(_test))
    logger.info("Test is not transformed, trained on, or evaluated in this run")

    xgb_model, xgb_best, xgb_table, xgb_val, xgb_actual, xgb_mask = train_xgboost(
        train_scaled, validation_scaled, train["load_observed"], observed_validation, scaler, logger
    )
    lstm_model, lstm_metrics, lstm_history, lstm_prediction, lstm_mask = train_lstm(
        train_scaled, validation_scaled, train["load_observed"], observed_validation, scaler, args.epochs, logger
    )
    output = PROJECT_ROOT / "outputs" / "step4"
    output.mkdir(parents=True, exist_ok=True)
    xgb_table.to_csv(output / "xgboost_tuning.csv", index=False)
    pd.DataFrame(
        {"feature": xgb_val.columns, "importance": xgb_model.feature_importances_}
    ).sort_values("importance", ascending=False).to_csv(output / "xgboost_feature_importance.csv", index=False)
    lstm_history.to_csv(output / "lstm_training_history.csv", index=False)
    xgb_prediction = pd.Series(xgb_model.predict(xgb_val), index=xgb_val.index)
    validation_predictions = pd.concat(
        [
            pd.DataFrame({"timestamp": xgb_val.index, "model": "XGBoost", "actual_load": inverse_load(xgb_actual, scaler), "forecast_load": inverse_load(xgb_prediction, scaler), "target_observed": xgb_mask}),
            pd.DataFrame({"timestamp": lstm_prediction.index, "model": "LSTM", "actual_load": inverse_load(validation_scaled.loc[lstm_prediction.index, "load"], scaler), "forecast_load": inverse_load(lstm_prediction, scaler), "target_observed": lstm_mask}),
        ],
        ignore_index=True,
    )
    validation_predictions["error"] = validation_predictions["actual_load"] - validation_predictions["forecast_load"]
    validation_predictions.to_csv(output / "ml_validation_predictions.csv", index=False)
    summary = {
        "status": "PASS",
        "test_metrics_calculated": False,
        "xgboost_best": xgb_best,
        "lstm_validation_metrics": lstm_metrics,
        "log_file": str(log_path),
        "feature_count": int(xgb_val.shape[1]),
        "lstm_window_hours": 24,
        "lstm_architecture": "LSTM(64) -> LSTM(32) -> Dense(1)",
    }
    (output / "ml_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("XGBoost best validation result: %s", xgb_best)
    logger.info("LSTM validation result: %s", lstm_metrics)
    logger.info("Saved outputs under %s", output)
    logger.info("Step 4 ML run finished")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
