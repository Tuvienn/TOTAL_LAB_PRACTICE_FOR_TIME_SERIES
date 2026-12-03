from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from forecast_utils import (  # noqa: E402
    baseline_forecast,
    build_lstm_sequences,
    build_xgb_lag_features,
    regression_metrics,
    scale_splits,
    split_by_time,
    walk_forward_baseline,
)


def make_frame(rows=96):
    index = pd.date_range("2020-01-01", periods=rows, freq="h")
    return pd.DataFrame(
        {
            "load": np.arange(rows, dtype=float),
            "temperature": np.linspace(10, 20, rows),
            "humidity": np.linspace(40, 60, rows),
            "wind_speed": np.ones(rows),
        },
        index=index,
    )


def test_split_is_chronological_and_has_expected_sizes():
    frame = make_frame(100)
    train, validation, test = split_by_time(frame)
    assert [len(part) for part in (train, validation, test)] == [70, 15, 15]
    assert train.index[-1] < validation.index[0] < test.index[0]


def test_split_rejects_unsorted_input():
    frame = make_frame(20).iloc[::-1]
    with pytest.raises(ValueError, match="chronological"):
        split_by_time(frame)


def test_scaler_is_fit_on_train_only():
    train = make_frame(70)
    validation = make_frame(15).set_axis(
        pd.date_range("2020-01-03T22:00", periods=15, freq="h")
    )
    test = make_frame(15).set_axis(
        pd.date_range("2020-01-04T13:00", periods=15, freq="h")
    )
    scaler, train_scaled, validation_scaled, test_scaled = scale_splits(
        train, validation, test
    )
    expected = StandardScaler().fit(train[["load", "temperature", "humidity", "wind_speed"]])
    np.testing.assert_allclose(scaler.mean_, expected.mean_)
    np.testing.assert_allclose(train_scaled.mean().to_numpy(), np.zeros(4), atol=1e-12)
    assert validation_scaled.index.equals(validation.index)
    assert test_scaled.index.equals(test.index)


def test_lag_features_are_past_only_and_timestamp_aligned():
    frame = make_frame(60)
    features, labels = build_xgb_lag_features(frame)
    assert features.index.equals(labels.index)
    assert "load_lag_1" in features
    first = features.index[0]
    assert features.loc[first, "load_lag_1"] == frame.loc[first - pd.Timedelta(hours=1), "load"]
    assert features.loc[first, "load_rolling_mean_6h"] == pytest.approx(
        frame.loc[first - pd.Timedelta(hours=6): first - pd.Timedelta(hours=1), "load"].mean()
    )
    assert labels.loc[first] == frame.loc[first, "load"]
    assert all("current" not in name.lower() for name in features.columns)


def test_lstm_sequences_end_before_their_target_timestamp():
    frame = make_frame(30)
    sequences, labels, target_index = build_lstm_sequences(frame, window_size=24)
    assert sequences.shape == (6, 24, 4)
    assert labels.shape == (6,)
    assert target_index[0] == frame.index[24]
    assert sequences[0, -1, 0] == frame.loc[frame.index[23], "load"]
    assert labels[0] == frame.loc[target_index[0], "load"]


def test_baselines_use_only_source_timestamps_before_targets():
    history = make_frame(48)["load"]
    targets = pd.DatetimeIndex([history.index[-1] + pd.Timedelta(hours=1)])
    persistence = baseline_forecast(history, targets, lag_hours=1)
    seasonal = baseline_forecast(history, targets, lag_hours=24)
    assert persistence.iloc[0] == 47.0
    assert seasonal.iloc[0] == 24.0
    assert seasonal.index.equals(targets)


def test_metrics_reject_zero_actuals_and_return_expected_values():
    result = regression_metrics([10, 20], [8, 25])
    assert result["MAE"] == pytest.approx(3.5)
    assert result["RMSE"] == pytest.approx(np.sqrt(14.5))
    assert result["MAPE (%)"] == pytest.approx(22.5)
    with pytest.raises(ValueError, match="MAPE"):
        regression_metrics([0, 1], [0, 1])


def test_walk_forward_baseline_updates_with_observed_targets():
    history = make_frame(24)["load"]
    targets = make_frame(3).set_axis(
        pd.date_range(history.index[-1] + pd.Timedelta(hours=1), periods=3, freq="h")
    )["load"]
    persistence = walk_forward_baseline(history, targets, lag_hours=1)
    assert persistence.tolist() == [23.0, 0.0, 1.0]
