"""Small, reusable helpers for the Practice 4 time-series workflow."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler


DEFAULT_COLUMNS = ("load", "temperature", "humidity", "wind_speed")


def split_by_time(
    frame: pd.DataFrame,
    train_fraction: float = 0.70,
    validation_fraction: float = 0.15,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split an already chronological frame without shuffling it."""

    if not 0 < train_fraction < 1:
        raise ValueError("train_fraction must be between 0 and 1")
    if not 0 <= validation_fraction < 1:
        raise ValueError("validation_fraction must be between 0 and 1")
    if train_fraction + validation_fraction >= 1:
        raise ValueError("train and validation fractions must leave test rows")
    if not frame.index.is_monotonic_increasing:
        raise ValueError("frame index must be chronological")

    n = len(frame)
    train_end = int(n * train_fraction)
    validation_end = int(n * (train_fraction + validation_fraction))
    if train_end < 1 or validation_end <= train_end or validation_end >= n:
        raise ValueError("fractions do not create three non-empty splits")
    return (
        frame.iloc[:train_end].copy(),
        frame.iloc[train_end:validation_end].copy(),
        frame.iloc[validation_end:].copy(),
    )


def scale_splits(
    train: pd.DataFrame,
    validation: pd.DataFrame,
    test: pd.DataFrame,
    columns: Sequence[str] = DEFAULT_COLUMNS,
) -> tuple[StandardScaler, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Fit a scaler on train only and transform the three chronological splits."""

    columns = list(columns)
    missing = [column for column in columns if column not in train.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")
    scaler = StandardScaler().fit(train[columns])

    def transform(part: pd.DataFrame) -> pd.DataFrame:
        values = scaler.transform(part[columns])
        return pd.DataFrame(values, index=part.index, columns=columns)

    return scaler, transform(train), transform(validation), transform(test)


def build_xgb_lag_features(
    data: pd.DataFrame,
    *,
    history: pd.DataFrame | None = None,
    columns: Sequence[str] = DEFAULT_COLUMNS,
    target: str = "load",
    window_size: int = 24,
) -> tuple[pd.DataFrame, pd.Series]:
    """Build past-only lag and rolling features for a forecast target.

    The returned row indexed by timestamp ``t`` predicts the target at ``t``.
    Therefore every feature is shifted at least one hour and cannot use the
    target or weather value at timestamp ``t``.
    """

    if window_size < 1:
        raise ValueError("window_size must be positive")
    columns = list(columns)
    if target not in columns:
        raise ValueError("target must be included in columns")
    missing = [column for column in columns if column not in data.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")

    prefix = history.tail(max(window_size + 1, 25)) if history is not None else None
    combined = pd.concat([prefix, data]) if prefix is not None else data.copy()
    if not combined.index.is_monotonic_increasing:
        raise ValueError("data and history must be chronological")

    features = pd.DataFrame(index=combined.index)
    for column in columns:
        for lag in range(1, window_size + 1):
            features[f"{column}_lag_{lag}"] = combined[column].shift(lag)

    past_target = combined[target].shift(1)
    features[f"{target}_rolling_mean_6h"] = past_target.rolling(6).mean()
    features[f"{target}_rolling_std_24h"] = past_target.rolling(24).std()
    features[f"{target}_trend_24h"] = (
        combined[target].shift(1) - combined[target].shift(25)
    )

    features = features.loc[data.index]
    labels = data[target].rename("target")
    valid = features.notna().all(axis=1) & labels.notna()
    return features.loc[valid], labels.loc[valid]


def build_lstm_sequences(
    data: pd.DataFrame,
    *,
    history: pd.DataFrame | None = None,
    columns: Sequence[str] = DEFAULT_COLUMNS,
    target: str = "load",
    window_size: int = 24,
) -> tuple[np.ndarray, np.ndarray, pd.DatetimeIndex]:
    """Build past-only LSTM windows and return their target timestamps."""

    if window_size < 1:
        raise ValueError("window_size must be positive")
    columns = list(columns)
    if target not in columns:
        raise ValueError("target must be included in columns")
    prefix = history.tail(window_size) if history is not None else None
    combined = pd.concat([prefix, data]) if prefix is not None else data.copy()
    start = window_size
    values = combined[columns].to_numpy(dtype=np.float32)
    targets = []
    sequences = []
    labels = []
    target_position = columns.index(target)
    for position in range(start, len(combined)):
        sequences.append(values[position - window_size : position])
        labels.append(values[position, target_position])
        targets.append(combined.index[position])
    return (
        np.asarray(sequences, dtype=np.float32),
        np.asarray(labels, dtype=np.float32),
        pd.DatetimeIndex(targets),
    )


def baseline_forecast(
    history: pd.Series,
    target_index: pd.DatetimeIndex,
    *,
    lag_hours: int,
) -> pd.Series:
    """Return a timestamp-based persistence/seasonal-naive forecast.

    ``history`` contains only observations available at the forecast origin.
    The source timestamp for every requested target is therefore strictly
    earlier than the target timestamp.
    """

    if lag_hours < 1:
        raise ValueError("lag_hours must be positive")
    if not isinstance(history.index, pd.DatetimeIndex):
        raise TypeError("history must have a DatetimeIndex")
    target_index = pd.DatetimeIndex(target_index)
    source_index = target_index - pd.Timedelta(hours=lag_hours)
    if len(source_index) and source_index.max() > history.index.max():
        raise ValueError("baseline source is not available in history")
    forecast = history.reindex(source_index)
    forecast.index = target_index
    return forecast.astype(float)


def walk_forward_baseline(
    history: pd.Series,
    targets: pd.Series,
    *,
    lag_hours: int,
) -> pd.Series:
    """Create a one-step baseline while adding each observed target in order."""

    if not isinstance(history.index, pd.DatetimeIndex) or not isinstance(
        targets.index, pd.DatetimeIndex
    ):
        raise TypeError("history and targets must use DatetimeIndex")
    if not targets.index.is_monotonic_increasing:
        raise ValueError("targets must be chronological")

    available = history.astype(float).copy()
    predictions: list[float] = []
    for timestamp, actual in targets.items():
        source = timestamp - pd.Timedelta(hours=lag_hours)
        predictions.append(float(available.get(source, np.nan)))
        if pd.notna(actual):
            available.loc[timestamp] = float(actual)
    return pd.Series(predictions, index=targets.index, name=f"baseline_lag_{lag_hours}h")


def assert_past_only_feature_names(features: pd.DataFrame) -> None:
    """Basic guard against accidentally adding current/future target features."""

    forbidden_tokens = ("current", "future", "target_t", "load_t")
    bad = [name for name in features.columns if any(token in name.lower() for token in forbidden_tokens)]
    if bad:
        raise ValueError(f"features look like current/future target leakage: {bad}")


def regression_metrics(y_true: Sequence[float], y_pred: Sequence[float]) -> dict[str, float]:
    """Calculate the three metrics used in the assignment."""

    actual = np.asarray(y_true, dtype=float).reshape(-1)
    predicted = np.asarray(y_pred, dtype=float).reshape(-1)
    if actual.shape != predicted.shape or actual.size == 0:
        raise ValueError("y_true and y_pred must have the same non-empty shape")
    if not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError("metrics require finite values")
    if (actual == 0).any():
        raise ValueError("MAPE is undefined when actual values contain zero")
    error = actual - predicted
    return {
        "MAE": float(np.mean(np.abs(error))),
        "RMSE": float(np.sqrt(np.mean(error**2))),
        "MAPE (%)": float(np.mean(np.abs(error / actual)) * 100.0),
    }
