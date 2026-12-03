# Practice 2 — Trạng thái hiện tại

## Core E01–E05

Core workflow đã được chạy lại và kiểm tra trong run ngày 2026-12-04.

- Notebook: 13 code cells chạy liên tục, không có error output.
- Dataset a10.csv: 204 quan sát theo tháng.
- Train/test: 163 tháng train và 41 tháng test theo thứ tự thời gian.
- Environment: Python 3.15.2, statsmodels 0.15.0, pandas 3.1.2, scikit-learn 1.9.1.
- Run: [2026-12-04_core_e01_e05](../../runs/2026-12-04_core_e01_e05/).

| Model | RMSE | Kết luận |
|---|---:|---|
| Seasonal-Naive (s=12) | 5.186466 | Baseline |
| ARIMA(1,1,1) | 4.865791 | Bỏ sót mùa vụ |
| ARIMA(2,1,1) | 4.834521 | Bỏ sót mùa vụ |
| SARIMA(1,1,1)(0,1,1,12) | 1.491533 | RMSE thấp nhất |

SARIMA cải thiện forecast rõ rệt, nhưng residual chưa hoàn toàn là white noise: Ljung–Box p-value là 0.0141166 ở lag 12 và 0.0109686 ở lag 24.

## E06 — AirPassengers

E06 đã được chạy lại trong [2026-12-04_advanced_e06](../../runs/2026-12-04_advanced_e06/).

| Model | RMSE | Kết luận |
|---|---:|---|
| ARIMA(1,1,1) | 96.327159 | Residual còn tự tương quan mạnh |
| SARIMA(0,1,1)(0,1,1,12) | 15.680392 | Residual đạt white-noise diagnostic |
| SARIMA(1,1,1)(0,1,1,12) | 14.917399 | RMSE thấp nhất; residual đạt white-noise diagnostic |

E06 là phần mở rộng độc lập; kết quả này không thay thế hay gộp vào kết luận cho core dataset a10.

## Evidence chính

- [Xác minh run](../../runs/2026-12-04_core_e01_e05/validation.md)
- [Runner log](../../runs/2026-12-04_core_e01_e05/runner.log)
- [Notebook log](../../runs/2026-12-04_core_e01_e05/Practice_2_Exercise.log)
- [Model summary](../../runs/2026-12-04_core_e01_e05/results/Model_Summary_Prac2_Exercise.txt)
- [Xác minh E06](../../runs/2026-12-04_advanced_e06/validation.md)
- [E06 notebook log](../../runs/2026-12-04_advanced_e06/Practice_2_Advanced.log)

## Việc còn lại

1. Duyệt bản hoàn thiện và audit cuối.
2. Sau khi được chấp nhận, thay thế thư mục Practice_2 chính rồi kiểm tra lại đường dẫn.
