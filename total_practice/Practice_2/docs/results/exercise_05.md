# E05 — Forecast và residual diagnostics

Tất cả forecast được đánh giá trên 41 tháng test và quy đổi về thang doanh số gốc.

| Model | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|
| Seasonal-Naive (s=12) | 4.256436 | 5.186466 | 20.097262 |
| ARIMA(1,1,1) | 3.833269 | 4.865791 | 18.493908 |
| ARIMA(2,1,1) | 3.806140 | 4.834521 | 18.357642 |
| SARIMA(1,1,1)(0,1,1,12) | 1.181254 | 1.491533 | 6.397792 |

SARIMA có RMSE thấp nhất và xử lý phần lớn cấu trúc mùa vụ bị bỏ sót bởi hai ARIMA không mùa vụ. Tuy nhiên, residual SARIMA vẫn có Ljung–Box p-value dưới 0.05 ở lag 12 và 24, nên chưa thể gọi là white noise hoàn toàn.

- [Forecast comparison](../../runs/2026-12-04_core_e01_e05/figures/05_forecast_comparison.png)
- [Residual diagnostics](../../runs/2026-12-04_core_e01_e05/figures/05_residual_diagnostics.png)
- [Model summary](../../runs/2026-12-04_core_e01_e05/results/Model_Summary_Prac2_Exercise.txt)
- [Validation](../../runs/2026-12-04_core_e01_e05/validation.md)
