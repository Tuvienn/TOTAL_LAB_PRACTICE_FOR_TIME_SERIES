# Chạy lại Bước 5

Lần chạy recursive 24 giờ lúc `2026-12-02 22:49` không hợp lệ để đánh giá model.

Forecast của các model đã ở đúng thang đo load, khoảng 20.000-40.000. Tuy nhiên
cột `actual_load` trong output bị inverse-scale thêm một lần, làm giá trị thật bị
phóng lên hàng trăm triệu và khiến MAE/RMSE/MAPE sai.

Script `scripts/run_step5_recursive_24h.py` đã được sửa: chỉ forecast được
inverse-scale; actual giữ nguyên thang đo gốc.

Kết quả trong `outputs/step5/` từ log
`run/archive/invalid_step5_recursive_24h_20261202_224925.log` không được dùng để kết luận.
Chạy lại script để ghi đè các file output bằng kết quả hợp lệ; log cũ vẫn được giữ
lại để truy vết.
