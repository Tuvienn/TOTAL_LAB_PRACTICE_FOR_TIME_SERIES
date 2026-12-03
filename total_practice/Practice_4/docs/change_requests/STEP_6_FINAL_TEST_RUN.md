# Bước 6 - Chạy Test cuối cùng

XGBoost đã được chọn trước từ Validation. Lần chạy này chỉ refit các cấu hình đã
khóa trên Train + Validation, sau đó đánh giá Test đúng một lần. Không dùng kết
quả Test để chỉnh tham số hoặc chọn lại model.

## Lệnh chạy

Tại thư mục `Practice_4`:

```bash
.venv/bin/python scripts/run_step6_final_test.py
```

## Kết quả cần gửi lại

- Đường dẫn log được in ra trong Terminal, tại `run/final/step6_final_test_*.log`.
- `outputs/step6/one_step_test_metrics.csv`
- `outputs/step6/recursive_24h_test_metrics.csv`
- `outputs/step6/final_test_summary.json`

Script tự lưu đầy đủ dự báo, metrics theo horizon, và log. Nó không ghi đè file
của Bước 5.

## Kiểm tra nhanh sau khi chạy

Log phải có các dòng `Step 6 final Test run finished` và `Saved outputs under`.
Sau đó gửi phần cuối log hoặc ba file metrics/summary trên để mình kiểm tra.
