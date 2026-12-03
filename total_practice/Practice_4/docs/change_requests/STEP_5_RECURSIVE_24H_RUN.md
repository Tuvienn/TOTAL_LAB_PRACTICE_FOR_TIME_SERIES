# Bước 5 - Script dự báo lặp 24 giờ

Script đã chuẩn bị nhưng chưa được chạy tự động vì bước này cần fit lại VAR,
XGBoost và LSTM trên Train.

## Cách chạy

Từ thư mục `Practice_4`:

```bash
.venv/bin/python scripts/run_step5_recursive_24h.py
```

Chạy thử nhanh 5 block trước:

```bash
.venv/bin/python scripts/run_step5_recursive_24h.py --max-origins 5
```

Khi chạy chính thức, không dùng `--max-origins`.

## Cách dùng weather

Mỗi forecast có horizon từ 1 đến 24 giờ. Weather tương lai không lấy từ actual
Validation. Thay vào đó, cả VAR, XGBoost và LSTM dùng weather seasonal-naive:

```text
weather(t + h) = weather(t + h - 24),  h = 1,...,24
```

Các timestamp weather này đều nằm ở hoặc trước forecast origin, nên không dùng
thông tin tương lai.

## Script làm gì

- Refit VAR, XGBoost và LSTM chỉ trên Train.
- Dùng cấu hình XGBoost và số epoch LSTM đã chọn từ Validation ở Bước 4.
- Chạy các block Validation 24 giờ không chồng lấn; block có target load thiếu bị bỏ qua.
- So sánh VAR, XGBoost, LSTM, persistence, seasonal-naive 24h và 168h.
- Lưu metric tổng và metric theo horizon 1-24.
- Không tính metric Test.

## Log và kết quả

Log:

```text
run/final/step5_recursive_24h_YYYYMMDD_HHMMSS.log
```

Kết quả:

```text
outputs/step5/recursive_24h_predictions.csv
outputs/step5/recursive_24h_metrics.csv
outputs/step5/recursive_24h_metrics_by_horizon.csv
outputs/step5/recursive_24h_summary.json
```
