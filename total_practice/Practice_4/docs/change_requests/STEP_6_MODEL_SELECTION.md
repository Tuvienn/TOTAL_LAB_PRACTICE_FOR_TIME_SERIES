# Bước 6 - Chốt model trước khi chạy Test

## Quyết định

XGBoost được chọn là model chính cho lần đánh giá cuối cùng.

## Cơ sở chọn

Quyết định chỉ dựa trên Validation, không dùng Test.

| Protocol | XGBoost | VAR | LSTM |
|---|---:|---:|---:|
| One-step RMSE | 496,096 | 731,916 | 605,544 |
| Recursive 24h RMSE | 2.542,436 | 2.611,240 | 2.926,202 |

XGBoost có RMSE thấp nhất ở cả hai cách đánh giá. Cả ba model cũng tốt hơn các
baseline trong recursive 24 giờ.

## Cấu hình được giữ cố định

```text
XGBoost: max_depth=7, n_estimators=997, learning_rate=0.05,
          subsample=0.8, colsample_bytree=0.8, random_state=42
LSTM:    LSTM(64) -> LSTM(32) -> Dense(1), 12 epochs, random_state=42
VAR:     lag=26, không sai phân trong lần chạy Validation
```

`n_estimators=997` được lấy từ best iteration 996 của lần Validation (đếm từ 0).
Đây là cấu hình tốt nhất trong khoảng đã thử, không phải khẳng định là tối ưu toàn
cục.

## Quy tắc cho Test

- Refit với Train + Validation.
- Không thay đổi hyperparameter sau khi mở Test.
- Report Test sẽ hiển thị XGBoost, VAR, LSTM và baseline để đối chiếu, nhưng không
  dùng Test để đổi quyết định chọn model chính.
- Recursive 24h tiếp tục dùng shared seasonal-naive weather path.
