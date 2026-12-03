# Practice 2 — ADF, ARIMA và SARIMA

Practice 2 phân tích chuỗi thời gian theo quy trình: chia dữ liệu theo thời gian, kiểm định tính dừng, chọn ứng viên từ ACF/PACF, fit model và đánh giá trên holdout.

## Dataset và notebook

| Phần | Dataset | Train / Test | Notebook |
|---|---|---|---|
| Core E01–E05 | Monthly Retail Sales (a10.csv), chu kỳ 12 tháng | 163 tháng (1991-07 đến 2005-01) / 41 tháng (2005-02 đến 2008-06) | [Practice_2_Exercise.ipynb](notebooks/Practice_2_Exercise.ipynb) |
| E06 mở rộng | AirPassengers, chu kỳ 12 tháng | 115 tháng / 29 tháng | [Practice_2_Advanced.ipynb](notebooks/Practice_2_Advanced.ipynb); [run đã kiểm tra](runs/2026-12-04_advanced_e06/) |

## Quy trình core E01–E05

1. Kiểm tra dữ liệu a10.csv, sau đó cố định train/test theo thứ tự thời gian.
2. Kiểm định ADF trên train. Chuỗi gốc không dừng; log(train) sau sai phân bậc 1 có p-value 0.004720.
3. ACF/PACF của chuỗi đã biến đổi gợi ý ARIMA(1,1,1) và ARIMA(2,1,1). Các đỉnh ở lag 12, 24, 36 cho thấy cần kiểm tra thành phần mùa vụ.
4. So sánh seasonal-naive baseline, hai ARIMA và SARIMA(1,1,1)(0,1,1,12) trên cùng 41 tháng test.

## Kết quả core đã kiểm tra

Run [2026-12-04_core_e01_e05](runs/2026-12-04_core_e01_e05/) hoàn tất không lỗi, với 13 code cells chạy tuần tự.

| Model | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|
| SARIMA(1,1,1)(0,1,1,12) | 1.181254 | 1.491533 | 6.397792 |
| ARIMA(2,1,1) | 3.806140 | 4.834521 | 18.357642 |
| ARIMA(1,1,1) | 3.833269 | 4.865791 | 18.493908 |
| Seasonal-Naive (s=12) | 4.256436 | 5.186466 | 20.097262 |

SARIMA có RMSE thấp nhất trên holdout. Tuy nhiên, residual SARIMA vẫn còn tự tương quan nhẹ: Ljung–Box p-value là 0.0141166 ở lag 12 và 0.0109686 ở lag 24. Vì vậy, không kết luận residual là white noise hoàn toàn.

## Kết quả E06

E06 là phần mở rộng độc lập trên AirPassengers, với 115 tháng train và 29 tháng test.

| Model | RMSE | Residual diagnostic |
|---|---:|---|
| ARIMA(1,1,1) | 96.327159 | Còn tự tương quan mạnh |
| SARIMA(0,1,1)(0,1,1,12) | 15.680392 | Đạt Ljung–Box tại lag 12 và 24 |
| SARIMA(1,1,1)(0,1,1,12) | 14.917399 | RMSE thấp nhất, đạt Ljung–Box |

Evidence E06: [validation](runs/2026-12-04_advanced_e06/validation.md), [notebook log](runs/2026-12-04_advanced_e06/Practice_2_Advanced.log), [forecast comparison](runs/2026-12-04_advanced_e06/figures/06_airpassengers_forecast_comparison.png) và [metrics CSV](runs/2026-12-04_advanced_e06/results/06_airpassengers_metrics.csv).

## Chạy lại core workflow

Từ thư mục Practice 2:

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m ipykernel install --user --name practice2_core --display-name "Python (Practice 2)"
~~~

Kiểm tra môi trường mà không fit model:

~~~bash
python scripts/run_practice2_core.py --run-id preflight_2026_12_04 --check-only
~~~

Chạy workflow với một run ID mới:

~~~bash
python scripts/run_practice2_core.py --run-id core_rerun_01
~~~

Script không ghi đè notebook nguồn, figures, results hoặc log đã có. Artifacts của mỗi lần chạy được lưu dưới runs/<run_id>/.

E06 chạy riêng:

~~~bash
python scripts/run_practice2_advanced.py --run-id advanced_e06_rerun_01
~~~

## Evidence của run đã kiểm tra

- [Xác minh run](runs/2026-12-04_core_e01_e05/validation.md)
- [Runner log](runs/2026-12-04_core_e01_e05/runner.log)
- [Notebook log](runs/2026-12-04_core_e01_e05/Practice_2_Exercise.log)
- [Model summary](runs/2026-12-04_core_e01_e05/results/Model_Summary_Prac2_Exercise.txt)
- [Forecast comparison](runs/2026-12-04_core_e01_e05/figures/05_forecast_comparison.png)
- [Residual diagnostics](runs/2026-12-04_core_e01_e05/figures/05_residual_diagnostics.png)
- [Xác minh E06](runs/2026-12-04_advanced_e06/validation.md)
- [E06 forecast comparison](runs/2026-12-04_advanced_e06/figures/06_airpassengers_forecast_comparison.png)

## Cấu trúc chính

~~~text
Practice_2/
├── datasets/raw/        # Dữ liệu gốc
├── notebooks/           # Notebook core và E06
├── scripts/             # Script chạy core workflow
├── runs/                # Log và artifacts theo từng run
├── outputs/             # Artifacts tham chiếu
├── docs/                # Kế hoạch, status, report và chỉ mục log
├── src/                 # Hàm load dữ liệu, ADF và plotting
└── tests/               # Unit tests hiện có
~~~

## Tài liệu liên quan

- [Lịch sử run](docs/logs/historical_runs.md)
- [Trạng thái hiện tại](docs/status/current_status.md)
- [Hướng dẫn script](scripts/README.md)
