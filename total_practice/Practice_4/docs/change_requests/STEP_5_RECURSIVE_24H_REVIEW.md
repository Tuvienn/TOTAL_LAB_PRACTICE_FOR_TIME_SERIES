# Bước 5 - Kết quả dự báo lặp 24 giờ

## Lần chạy hợp lệ

- Log: `run/final/step5_recursive_24h_20261202_230014.log`
- Test không được dùng.
- Có 217 block Validation, mỗi block 24 giờ, tổng cộng 5.208 forecast cho mỗi model.
- Hai block có target `load` thiếu được loại khỏi đánh giá; bốn timestamp còn lại
  ở cuối Validation không đủ 24 giờ để tạo block hoàn chỉnh.

## Quy tắc weather

Trong từng block, weather tương lai được tạo theo seasonal-naive 24 giờ cho cả
VAR, XGBoost và LSTM. Không dùng weather actual sau forecast origin.

## Kết quả Validation - Recursive 24 giờ

| Model | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| XGBoost | 1.630,240 | 2.542,436 | 5,766% |
| VAR | 1.839,545 | 2.611,240 | 6,436% |
| LSTM | 1.913,877 | 2.926,202 | 7,120% |
| Seasonal Naive 24h | 2.438,831 | 3.519,716 | 8,467% |
| Seasonal Naive 168h | 2.572,675 | 3.666,874 | 8,878% |
| Persistence | 3.772,443 | 4.981,911 | 14,211% |

XGBoost có RMSE thấp nhất. Cả ba model đều tốt hơn ba baseline trong forecast lặp
24 giờ.

## Kiểm tra kết quả

- Actual và forecast đều ở thang đo load gốc, khoảng 18.688-40.068.
- Không có forecast bị thiếu.
- Tính lại MAE, RMSE và MAPE trực tiếp từ prediction CSV cho kết quả khớp file metric.
- Sai số tăng theo horizon, đúng với đặc tính recursive forecast. Ví dụ RMSE của
  XGBoost tăng từ 233,656 tại horizon 1 lên 3.472,274 tại horizon 24.

## Lưu ý

Kết quả recursive khác với one-step Validation nên không nên so sánh trực tiếp
hai cột số. One-step cho biết chất lượng dự báo trước một giờ khi có dữ liệu mới;
recursive cho biết sai số khi phải dùng dự báo trước đó liên tiếp trong 24 giờ.

Chưa dùng Test và chưa chốt model cuối cùng.
