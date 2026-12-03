# Bước 1 - Kiểm tra dữ liệu và cách dự báo

## Nguồn dữ liệu

- Nguồn: [Energy Consumption, Generation, Prices and Weather trên Kaggle](https://www.kaggle.com/datasets/nicholasjhana/energy-consumption-generation-prices-and-weather)
- Dữ liệu load được ghép với weather của thành phố Madrid.
- File dùng trong notebook: `datasets/processed/electricity_load_weather_hourly.csv`.

## Kiểm tra dữ liệu hiện tại

| Nội dung | Kết quả |
|---|---:|
| Số dòng | 35.064 |
| Khoảng thời gian | 2014-12-31 23:00 UTC - 2018-12-31 22:00 UTC |
| Tần suất | 1 giờ |
| Timestamp trùng | 0 |
| Khoảng thời gian bất thường | 0 |
| Missing `load` | 36 |
| Missing weather | 0 |

Các giá trị `load` bị thiếu được giữ lại trong dữ liệu gốc. Khi tạo input, notebook
chỉ forward-fill theo quá khứ; các dòng thiếu target không được dùng để tính metric.

## Chia dữ liệu

| Tập | Số dòng | Thời gian |
|---|---:|---|
| Train | 24.544 | 2014-12-31 23:00 - 2017-10-19 14:00 UTC |
| Validation | 5.260 | 2017-10-19 15:00 - 2018-05-26 18:00 UTC |
| Test | 5.260 | 2018-05-26 19:00 - 2018-12-31 22:00 UTC |

Thứ tự thời gian được giữ nguyên, không shuffle và ba tập không chồng lấn.

## Cách hiểu bài toán

Bài toán được thống nhất là dùng thông tin có đến thời điểm `t` để dự báo phụ tải
ở thời điểm `t+1`.

## Vấn đề cần xử lý ở bước sau

Trong code hiện tại, XGBoost và LSTM dùng weather quan sát ở timestamp tương lai
khi chạy recursive validation/test, trong khi VAR tự dự báo cả vector weather. Vì
vậy ba mô hình chưa dùng cùng một giả định về thông tin weather. Vấn đề này sẽ
được sửa ở bước tạo feature và thiết kế forecast; chưa thay đổi trong Bước 1.

## Kết luận

Bước 1 hoàn tất về kiểm tra dữ liệu và xác định bài toán. Dataset, split và các
vấn đề cần sửa đã được ghi lại; chưa chạy lại mô hình và chưa thay đổi kết quả cũ.
