# Bước 3 - Kết quả VAR

## Lần chạy được dùng

- Log: `run/final/step3_var_20261202_193809.log`
- Chỉ dùng Train và Validation; không có Test metric.
- Validation có 5.260 timestamp, trong đó 5.258 target `load` quan sát được.

## ADF trên Train

| Biến | ADF statistic | p-value | Kết luận ở mức 5% |
|---|---:|---:|---|
| load | -19,6755 | < 0,000001 | Dừng |
| temperature | -4,6180 | 0,000120 | Dừng |
| humidity | -6,6727 | < 0,000001 | Dừng |
| wind_speed | -13,3621 | < 0,000001 | Dừng |

Do đó lần chạy này không cần sai phân.

## VAR

- Lag được chọn theo BIC: 26.
- VAR ổn định.
- Validation: MAE `443,791`, RMSE `731,916`, MAPE `1,576%`.
- Prediction CSV có 5.260 dòng, không có forecast bị thiếu; metric đã được tính
  lại từ 5.258 target quan sát được và khớp với file summary.

## So sánh tạm thời trên Validation

| Model | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| XGBoost | 295,731 | 496,096 | 1,038% |
| LSTM | 396,339 | 605,544 | 1,394% |
| VAR | 443,791 | 731,916 | 1,576% |

XGBoost đang tốt nhất trong ba model đã chạy. Đây chưa phải kết luận cuối vì
chưa có persistence và seasonal-naive trên cùng các timestamp; cũng chưa dùng
Test.
