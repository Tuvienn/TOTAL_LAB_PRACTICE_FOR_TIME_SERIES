# Bước 3 - Script chạy VAR

Bước này cần train VAR, nên script đã được chuẩn bị nhưng chưa được chạy tự động.

## Script

`scripts/run_step3_var.py`

## Cách chạy

Chạy từ thư mục `Practice_4`:

```bash
.venv/bin/python scripts/run_step3_var.py
```

Có thể đổi giới hạn lag khi cần:

```bash
.venv/bin/python scripts/run_step3_var.py --maxlags 48
```

## Script sẽ làm gì

- Đọc dữ liệu processed và giữ nguyên tập Test.
- Chia Train/Validation/Test theo split hiện tại.
- Fit scaler chỉ trên Train.
- Chạy ADF trên bốn biến Train.
- Sai phân những biến chưa dừng, chọn lag VAR theo BIC và fit VAR trên Train.
- Kiểm tra stability của VAR.
- Tạo forecast một bước trên Validation; sau mỗi bước chỉ thêm vector thực tế
  đã quan sát vào lịch sử cho bước kế tiếp.
- Tính metric Validation cho `load`.

## File log và kết quả

Mỗi lần chạy tự tạo log tại:

```text
run/final/step3_var_YYYYMMDD_HHMMSS.log
```

Kết quả được lưu tại `outputs/step3/`:

- `var_adf.csv`
- `var_validation_predictions.csv`
- `var_summary.json`

Script không tính metric Test và không thay đổi model XGBoost/LSTM.
