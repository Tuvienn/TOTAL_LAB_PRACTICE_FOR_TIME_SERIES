# Bước 4 - Script chạy XGBoost và LSTM

Script đã được chuẩn bị nhưng chưa được chạy tự động.

## Cách chạy

Từ thư mục `Practice_4`:

```bash
.venv/bin/python scripts/run_step4_ml.py
```

Nếu chỉ muốn thử nhanh, có thể giảm số epoch của LSTM:

```bash
.venv/bin/python scripts/run_step4_ml.py --epochs 10
```

Khi chạy chính thức, nên giữ mặc định 30 epoch.

## Script làm gì

- Chỉ dùng Train và Validation; không transform, train hoặc tính metric trên Test.
- Tạo 99 lag/rolling features cho XGBoost bằng dữ liệu quá khứ.
- Thử một số cấu hình XGBoost, chọn theo RMSE Validation và dùng early stopping.
- Train LSTM với kiến trúc `LSTM(64) -> LSTM(32) -> Dense(1)` và early stopping.
- Loại các timestamp có `load` gốc bị thiếu khỏi target/metric.
- Lưu prediction Validation để có thể kiểm tra lại số liệu.

## Log và kết quả

Log:

```text
run/final/step4_ml_YYYYMMDD_HHMMSS.log
```

Kết quả:

```text
outputs/step4/xgboost_tuning.csv
outputs/step4/xgboost_feature_importance.csv
outputs/step4/lstm_training_history.csv
outputs/step4/ml_validation_predictions.csv
outputs/step4/ml_summary.json
```

Sau khi chạy, gửi tên file log hoặc thông báo đã chạy xong để kiểm tra kết quả.
