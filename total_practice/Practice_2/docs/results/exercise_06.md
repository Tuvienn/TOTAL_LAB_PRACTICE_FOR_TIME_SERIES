# E06 — AirPassengers extension

E06 dùng AirPassengers như một phần mở rộng độc lập với 115 tháng train và 29 tháng test.

| Model | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|
| ARIMA(1,1,1) | 84.254030 | 96.327159 | 21.006029 |
| SARIMA(0,1,1)(0,1,1,12) | 12.604245 | 15.680392 | 2.828128 |
| SARIMA(1,1,1)(0,1,1,12) | 12.164590 | 14.917399 | 2.785969 |

SARIMA(1,1,1)(0,1,1,12) có RMSE thấp nhất. Cả hai SARIMA đều vượt qua Ljung–Box diagnostic tại lag 12 và 24; ARIMA không mùa vụ thì không.

- [Validation](../../runs/2026-12-04_advanced_e06/validation.md)
- [Forecast comparison](../../runs/2026-12-04_advanced_e06/figures/06_airpassengers_forecast_comparison.png)
- [Metrics CSV](../../runs/2026-12-04_advanced_e06/results/06_airpassengers_metrics.csv)
- [Diagnostics CSV](../../runs/2026-12-04_advanced_e06/results/06_airpassengers_model_diagnostics.csv)
