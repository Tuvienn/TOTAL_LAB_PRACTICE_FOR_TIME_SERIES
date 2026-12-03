# E04 — ACF/PACF và model candidates

ACF/PACF được tính trên log(train) sau sai phân bậc 1, với 36 lags.

- ACF ngắn hạn nổi bật tại lag 1, gợi ý q = 1.
- PACF gợi ý p = 1 hoặc p = 2.
- Các đỉnh ACF tại lag 12, 24 và 36 cho thấy mùa vụ 12 tháng còn mạnh.

E05 vì vậy so sánh ARIMA(1,1,1), ARIMA(2,1,1) và SARIMA(1,1,1)(0,1,1,12), với seasonal-naive làm baseline.

- [Figure ACF/PACF](../../runs/2026-12-04_core_e01_e05/figures/03_acf_pacf_log_first_differenced.png)
- [Notebook log](../../runs/2026-12-04_core_e01_e05/Practice_2_Exercise.log)
