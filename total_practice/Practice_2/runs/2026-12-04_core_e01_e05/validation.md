# Xác minh run E01–E05

**Trạng thái:** đạt.

## Kiểm tra thực thi

- Notebook hoàn tất thành công; runner.log ghi nhận trạng thái completed.
- Có 13 code cells, thực thi liên tục từ 1 đến 13.
- Notebook hoàn tất không lỗi; runner.log và notebook log xác nhận quá trình thực thi.
- Artifacts gồm log notebook, environment, 6 figures E01–E05 và model summary.

## Kiểm tra quy trình

- Dataset a10.csv: 204 quan sát theo tháng.
- Train: 163 quan sát, từ 1991-07 đến 2005-01.
- Test: 41 quan sát, từ 2005-02 đến 2008-06.
- ADF, sai phân, ACF/PACF và fit model dùng train; test chỉ dùng cho forecast evaluation.

## Holdout metrics

| Model | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|
| SARIMA(1,1,1)(0,1,1,12) | 1.181254 | 1.491533 | 6.397792 |
| ARIMA(2,1,1) | 3.806140 | 4.834521 | 18.357642 |
| ARIMA(1,1,1) | 3.833269 | 4.865791 | 18.493908 |
| Seasonal-Naive (s=12) | 4.256436 | 5.186466 | 20.097262 |

Các metrics khớp run tham chiếu; sai khác ở mức rất nhỏ do môi trường thư viện.

## Kết luận khoa học

SARIMA(1,1,1)(0,1,1,12) có RMSE thấp nhất trên holdout 41 tháng. Tuy nhiên, residual SARIMA chưa hoàn toàn là white noise: Ljung–Box p-value là 0.0141166 ở lag 12 và 0.0109686 ở lag 24. Kết luận phù hợp là SARIMA xử lý phần lớn mùa vụ và cải thiện forecast rõ rệt, nhưng vẫn còn tự tương quan nhẹ.
