# Bước 6 - Cách xử lý target thiếu

Chuỗi dữ liệu giữ nguyên từng timestamp theo giờ. Nếu `load` bị thiếu, giá trị
được forward-fill từ quá khứ chỉ để tạo input liên tục cho lag, window và VAR.
Timestamp đó vẫn có cờ `load_observed=False`.

Khi tính metric one-step, chỉ các hàng có `load_observed=True` mới được dùng.
Do đó hai target thiếu trong Test không được coi là giá trị thật để chấm model.
Recursive 24 giờ chỉ dùng block có đủ 24 target quan sát được.

`scripts/recalculate_step6_metrics.py` chỉ đọc các prediction CSV đã lưu để cập
nhật metric và summary; script không train, không dự báo và không chạy Test lại.
