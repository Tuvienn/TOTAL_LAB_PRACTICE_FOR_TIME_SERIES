# Run logs

Chỉ các log trong `final/` được dùng cho bảng, biểu đồ và kết luận trong
notebook. Tất cả được tạo từ các script trong `scripts/` và có timestamp trong
tên file.

| Log | Vai trò |
|---|---|
| `final/step3_var_20261202_193809.log` | VAR one-step trên Validation |
| `final/validation_baselines_20261202_194100.log` | Baseline one-step trên Validation |
| `final/step4_ml_20261202_193030.log` | Chọn XGBoost và LSTM trên Validation |
| `final/step5_recursive_24h_20261202_230014.log` | Recursive 24 giờ trên Validation |
| `final/step6_final_test_20261202_232527.log` | Refit và Test cuối cùng |
| `final/step6_metrics_recalculation_20261203_001007.log` | Tính lại metric one-step, chỉ dùng target quan sát thật |
| `final/practice4.log` | Lần chạy notebook gần nhất; chỉ đọc artifact và tạo bảng/biểu đồ |

`archive/` không được dùng để báo cáo:

- `superseded_*`: lần chạy đã có bản sau thay thế.
- `invalid_*`: lần chạy có lỗi kỹ thuật. Ví dụ, log recursive đầu tiên bị
  inverse-scale hai lần; xem `docs/change_requests/STEP_5_RERUN_NOTE.md`.

Lưu ý: `final/step6_final_test_20261202_232527.log` ghi metric one-step ban đầu
trên 5.260 dòng, gồm hai target `load` bị thiếu gốc. Metric dùng trong notebook,
CSV và báo cáo là bản đã hiệu chỉnh tại
`final/step6_metrics_recalculation_20261203_001007.log`, chỉ chấm 5.258 target
quan sát thật.
