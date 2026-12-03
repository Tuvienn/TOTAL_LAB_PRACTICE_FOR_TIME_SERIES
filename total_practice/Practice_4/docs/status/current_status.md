# Current Status — Practice 4

Trạng thái dự án: `FINALIZED`.

## Dataset và provenance

- Canonical file: `datasets/processed/electricity_load_weather_hourly.csv`.
- Nguồn: [Energy Consumption, Generation, Prices and Weather (Kaggle)](https://www.kaggle.com/datasets/nicholasjhana/energy-consumption-generation-prices-and-weather).
- Weather được lọc cho Madrid và ghép với load theo giờ.
- Dữ liệu có 35.064 dòng, từ `2014-12-31 23:00 UTC` đến
  `2018-12-31 22:00 UTC`; không có timestamp trùng hoặc khoảng thời gian bất
  thường.
- Có 36 target `load` thiếu; weather đầy đủ. Input dùng forward-fill từ quá
  khứ, còn target thiếu gốc bị loại khỏi metric.

Checksum raw để truy xuất:

```text
datasets/raw/energy_dataset.csv
14cd13e020d87af0ab49db8e0f1e4d308320ec5b8d2dec23bab4d27c75c7733a

datasets/raw/weather_features.csv
3566c3c21179d4fc6691eec6d37a6cfe8fe6a4d9e097f95e4fda4a29dc683b18
```

## Protocol đã chốt

- Train/Validation/Test lần lượt có 24.544, 5.260 và 5.260 dòng.
- Validation chọn cấu hình; Test chỉ được dùng sau khi cấu hình đã khóa.
- One-step cập nhật lịch sử bằng giá trị đã quan sát sau mỗi dự báo.
- Recursive 24h đưa load dự báo vào lịch sử và dùng weather seasonal-naive 24h
  chung cho cả ba model.
- XGBoost được chọn từ Validation, sau đó refit trên Train + Validation trước
  khi chạy Test.

## Kết quả Test cuối

| Protocol | Model tốt nhất | MAE | RMSE | MAPE | Số target |
|---|---|---:|---:|---:|---:|
| One-step | XGBoost | 272.343 | 429.885 | 0.951% | 5.258 |
| Recursive 24h | XGBoost | 1771.954 | 2548.791 | 6.168% | 5.208 |

## Nơi kiểm chứng

- Notebook: `notebooks/practice4.ipynb`.
- Test metrics: `outputs/step6/`.
- Validation metrics: `outputs/step3/`, `outputs/step4/`, `outputs/step5/`.
- Log được dùng: `run/final/`; giải thích tại `run/README.md`.
- Tóm tắt cho người đọc: `docs/FINAL_SUMMARY.md`.

Thư mục `archive/` giữ output và dashboard từ pipeline notebook cũ. Chúng chỉ
phục vụ truy vết, không được dùng cho bảng, biểu đồ hoặc kết luận cuối.
