# Bước 4 - Kết quả XGBoost và LSTM

## Lần chạy

- Log: `run/final/step4_ml_20261202_193030.log`
- Chỉ dùng Train và Validation; không tính metric trên Test.
- Validation có 5.260 timestamp, trong đó 5.258 target `load` quan sát được và
  được dùng để tính metric.

## Kết quả Validation

| Model | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| XGBoost | 295,731 | 496,096 | 1,038% |
| LSTM | 396,339 | 605,544 | 1,394% |

Với các cấu hình đã thử, XGBoost tốt hơn LSTM trên Validation.

### XGBoost

- Cấu hình tốt nhất: `max_depth=7`, `n_estimators=1000`.
- Best iteration: 996.
- `load_lag_1` là feature quan trọng nhất, tiếp theo là các lag load gần và
  `load_trend_24h`.

Best iteration nằm rất gần giới hạn 1.000 cây. Điều này cho thấy khoảng thử hiện
tại có thể chưa đủ rộng; chưa nên xem đây là cấu hình cuối cùng trước khi so
sánh với VAR và các baseline.

### LSTM

- Kiến trúc: `LSTM(64) -> LSTM(32) -> Dense(1)`.
- Validation loss thấp nhất ở epoch 12.
- Early stopping dừng ở epoch 18 sau khi validation loss không còn cải thiện.

LSTM có dấu hiệu bắt đầu overfit nhẹ sau epoch 12, nhưng early stopping đã khôi
phục trọng số tốt nhất trên Validation.

## Cần làm tiếp

- Chạy Bước 3 để có kết quả VAR trên cùng Validation.
- Tính baseline persistence, seasonal-naive 24h và 168h trên cùng timestamp.
- Sau đó mới quyết định có cần mở rộng `n_estimators` của XGBoost hay không.
- Chưa chọn model cuối cùng và chưa mở Test.
