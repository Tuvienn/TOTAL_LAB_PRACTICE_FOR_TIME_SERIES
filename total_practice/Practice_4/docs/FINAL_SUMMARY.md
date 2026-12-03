# Final summary — Practice 4

## Bài toán

Dự báo `load(t+1)` từ thông tin có đến giờ `t`, dùng load và weather của Madrid.
Dữ liệu được chia theo thời gian: 70% Train, 15% Validation và 15% Test.

Validation chọn model và cấu hình. Sau đó XGBoost, VAR và LSTM được refit trên
Train + Validation; Test được đánh giá một lần. Target `load` thiếu gốc không
được tính metric.

## Kết quả

| Protocol | Model | MAE | RMSE | MAPE | n |
|---|---|---:|---:|---:|---:|
| One-step Test | XGBoost | 272.343 | 429.885 | 0.951% | 5.258 |
| One-step Test | LSTM | 376.948 | 545.988 | 1.312% | 5.258 |
| One-step Test | VAR | 418.344 | 639.551 | 1.490% | 5.258 |
| Recursive 24h Test | XGBoost | 1771.954 | 2548.791 | 6.168% | 5.208 |
| Recursive 24h Test | LSTM | 2093.036 | 2835.693 | 7.252% | 5.208 |
| Recursive 24h Test | VAR | 2215.972 | 2925.074 | 7.708% | 5.208 |

XGBoost được chọn từ Validation và giữ vị trí tốt nhất trên Test ở cả hai
protocol. Sai số recursive cao hơn one-step vì từng dự báo được dùng làm lịch
sử cho bước kế tiếp.

Trong recursive 24h, weather tương lai không dùng giá trị thực tế: cả ba model
dùng weather seasonal-naive 24h. Vì vậy so sánh giữa VAR, XGBoost và LSTM dùng
cùng một giả định đầu vào.

## Tài liệu và artifact

- [Notebook chính](../notebooks/practice4.ipynb)
- [Test metrics](../outputs/step6/)
- [Validation artifacts](../outputs/step3/), [Step 4](../outputs/step4/), [Step 5](../outputs/step5/)
- [Log hợp lệ](../run/README.md)
- [Trạng thái và provenance](status/current_status.md)
