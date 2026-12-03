# Xác minh run E06

**Trạng thái:** đạt.

- Notebook hoàn tất thành công; runner.log và Practice_2_Advanced.log xác nhận quá trình thực thi.
- Dataset AirPassengers có 144 quan sát theo tháng.
- Train/test: 115 tháng train (1949-01 đến 1958-07) và 29 tháng test (1958-08 đến 1960-12).
- Artifacts gồm environment, log, 5 figures và 6 bảng CSV.

| Model | MAE | RMSE | MAPE (%) | White noise at lag 12/24 |
|---|---:|---:|---:|---|
| ARIMA(1,1,1) | 84.254030 | 96.327159 | 21.006029 | No |
| SARIMA(0,1,1)(0,1,1,12) | 12.604245 | 15.680392 | 2.828128 | Yes |
| SARIMA(1,1,1)(0,1,1,12) | 12.164590 | 14.917399 | 2.785969 | Yes |

SARIMA(1,1,1)(0,1,1,12) có RMSE thấp nhất. Cả hai SARIMA đều có Ljung–Box p-value lớn hơn 0.05 tại lag 12 và 24.
