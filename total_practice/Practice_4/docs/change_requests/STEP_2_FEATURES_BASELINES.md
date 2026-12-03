# Bước 2 - Đặc trưng và mô hình cơ sở

## Đã làm

- Thêm các hàm dùng chung trong `src/forecast_utils.py` cho:
  - chia dữ liệu theo thời gian;
  - fit `StandardScaler` trên train rồi transform validation/test;
  - tạo lag và rolling features chỉ từ dữ liệu quá khứ;
  - tính MAE, RMSE, MAPE;
  - tạo persistence và seasonal-naive theo kiểu walk-forward.
- Notebook đã dùng helper mới khi tạo feature cho XGBoost.
- Bổ sung ba mốc so sánh: persistence, seasonal-naive 24 giờ và seasonal-naive
  168 giờ.
- Thêm test cho split, scaling train-only, timestamp của feature, leakage cơ bản,
  baseline và metric.

## Kiểm tra

- Tất cả 49 code cell của notebook vẫn biên dịch được.
- Test mới: `7 passed`.
- Chưa chạy lại quá trình train hoặc mở lại tập Test để chọn mô hình.

## Ghi chú

Các baseline đã được đưa vào bảng metric của notebook, nhưng kết quả hiển thị
trong notebook hiện vẫn là output của lần chạy trước. Cần chạy notebook lại ở
bước đánh giá sau khi quy tắc weather cho recursive forecast được chốt.
