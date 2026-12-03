# Practice 4 — Multivariate Time Series Forecasting

Bài thực hành dự báo phụ tải điện theo giờ từ lịch sử `load`, nhiệt độ, độ ẩm và
tốc độ gió bằng VAR, XGBoost và LSTM.

<p>
<a href="docs/FINAL_SUMMARY.md" style="color:#1f6feb; font-weight:600;">🔗 Final Summary</a>
&nbsp; · &nbsp;
<a href="notebooks/practice4.ipynb" style="color:#1f6feb; font-weight:600;">🔗 Notebook chính</a>
&nbsp; · &nbsp;
<a href="outputs/step6/" style="color:#1f6feb; font-weight:600;">🔗 Final Test artifacts</a>
&nbsp; · &nbsp;
<a href="run/README.md" style="color:#1f6feb; font-weight:600;">🔗 Run logs</a>
</p>

## 1. Mục tiêu

- Dự báo `load(t+1)` từ thông tin có đến giờ `t`.
- Dùng 24 giờ lịch sử gần nhất của `load`, temperature, humidity và wind speed.
- So sánh VAR, XGBoost và LSTM bằng RMSE, MAE, MAPE.
- Phân biệt đánh giá one-step và recursive 24 giờ.

## 2. Kết quả Test cuối

XGBoost được chọn bằng Validation trước khi mở Test và đạt kết quả tốt nhất ở cả
hai protocol.

| Protocol | Model | RMSE | MAE | MAPE |
|---|---|---:|---:|---:|
| One-step Test | XGBoost | 429.885 | 272.343 | 0.951% |
| One-step Test | LSTM | 545.988 | 376.948 | 1.312% |
| One-step Test | VAR | 639.551 | 418.344 | 1.490% |
| Recursive 24h Test | XGBoost | 2548.791 | 1771.954 | 6.168% |
| Recursive 24h Test | LSTM | 2835.693 | 2093.036 | 7.252% |
| Recursive 24h Test | VAR | 2925.074 | 2215.972 | 7.708% |

Xem số liệu đầy đủ tại [One-step Test metrics](outputs/step6/one_step_test_metrics.csv),
[Recursive 24h Test metrics](outputs/step6/recursive_24h_test_metrics.csv) và
[prediction files](outputs/step6/).

## 3. Dataset và thiết kế đánh giá

- Nguồn: [Energy Consumption, Generation, Prices and Weather (Kaggle)](https://www.kaggle.com/datasets/nicholasjhana/energy-consumption-generation-prices-and-weather).
- Weather dùng cho Madrid; file modeling là
  `datasets/processed/electricity_load_weather_hourly.csv`.
- Dữ liệu có 35.064 dòng, chia theo thời gian: 24.544 Train, 5.260 Validation,
  5.260 Test.
- Target `load` thiếu được forward-fill từ quá khứ chỉ để tạo input liên tục;
  target thiếu gốc không được dùng để tính metric.
- Validation chọn cấu hình. Trước Test, model được refit trên Train + Validation.

Hai protocol được giữ riêng:

- **One-step:** dự báo giờ kế tiếp, sau đó mới cập nhật lịch sử bằng giá trị đã
  quan sát.
- **Recursive 24h:** load dự báo được đưa vào lịch sử. Weather ở 24 giờ tương
  lai dùng seasonal-naive 24h chung cho VAR, XGBoost và LSTM; không dùng weather
  thực tế tương lai.

## 4. Artifact và liên kết kết quả

| Nội dung | Artifact |
|---|---|
| VAR và baseline one-step Validation | [outputs/step3/](outputs/step3/) |
| XGBoost/LSTM one-step Validation | [outputs/step4/](outputs/step4/) |
| Recursive 24h Validation | [outputs/step5/](outputs/step5/) |
| Final Test: predictions, metrics, summary | [outputs/step6/](outputs/step6/) |
| Log hợp lệ và cách đọc log | [run/README.md](run/README.md) |
| Status, provenance và phạm vi final | [docs/status/current_status.md](docs/status/current_status.md) |
| Tóm tắt cuối | [docs/FINAL_SUMMARY.md](docs/FINAL_SUMMARY.md) |

Các file trong [archive/](archive/) chỉ được giữ để truy vết pipeline cũ; chúng
không được dùng cho bảng, biểu đồ hoặc kết luận final.

## 5. Notebook và môi trường

Notebook chính là [notebooks/practice4.ipynb](notebooks/practice4.ipynb).

- Chọn kernel **Practice 4 (.venv, Python 3.12)**.
- Không cài package trực tiếp trong notebook.
- Dependency được pin trong [requirements.txt](requirements.txt).
- Hướng dẫn môi trường: [docs/environment.md](docs/environment.md).

**Run All** chỉ chạy data audit, EDA và đọc artifact đã lưu; không train model
hoặc chạy Test lại. Log notebook được ghi tại
[run/final/practice4.log](run/final/practice4.log).

## 6. Cấu trúc thư mục

```text
Practice_4/
├── archive/                 # pipeline và kết quả cũ, chỉ để truy vết
├── datasets/
│   ├── raw/                 # raw source, bất biến
│   └── processed/           # canonical processed dataset
├── docs/
│   ├── FINAL_SUMMARY.md
│   └── status/
├── notebooks/
│   └── practice4.ipynb
├── outputs/
│   ├── step3/ ... step6/    # artifact final
├── run/
│   ├── final/               # log dùng cho báo cáo
│   └── archive/             # log cũ hoặc lỗi kỹ thuật
├── scripts/                 # script chạy các bước modeling
├── src/
└── tests/
```

## 7. Kiểm tra nhanh

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_forecast_utils.py
```

Sau đó kiểm tra [Final Test artifacts](outputs/step6/) và
[Run log index](run/README.md). Không thay đổi raw dataset hoặc dùng Test để
chọn lại model.
