# Kế hoạch chỉnh sửa Practice 4

Trước mắt chỉ lập kế hoạch, chưa sửa notebook hay chạy lại kết quả. Các bước sẽ
được thực hiện lần lượt để dễ kiểm tra và tránh làm sai phần đã hoàn thành.

## Quy tắc chạy training

- Khi một bước cần train model, mình sẽ gửi script và lệnh chạy trước.
- Người dùng sẽ tự chạy script trong môi trường Practice 4.
- Mỗi lần chạy phải ghi log vào `run/final/`.
- Mình chỉ kiểm tra và phân tích log/kết quả sau khi người dùng gửi lại hoặc xác
  nhận đã chạy xong.
- Không tự động train model trong các bước tiếp theo.

## Bước 1: Kiểm tra dữ liệu và cách dự báo

- Bổ sung nguồn dữ liệu đã dùng:
  <https://www.kaggle.com/datasets/nicholasjhana/energy-consumption-generation-prices-and-weather>
- Ghi rõ các file dữ liệu, cách lấy thời tiết của Madrid và khoảng thời gian sử dụng.
- Thống nhất bài toán: dùng dữ liệu đến giờ `t` để dự báo phụ tải ở giờ `t+1`.
- Kiểm tra lại cách chia dữ liệu 70% train, 15% validation và 15% test.
- Làm rõ weather ở tương lai có được biết trước hay không. Khi đánh giá, không
  được vô tình đưa weather thực tế của tương lai vào đầu vào của một số mô hình.

## Bước 2: Sửa phần tạo đặc trưng và thêm mô hình cơ sở

- Kiểm tra lại các lag 24 giờ, rolling mean, rolling standard deviation và trend.
- Đảm bảo mọi đặc trưng chỉ dùng dữ liệu đã có trước thời điểm dự báo.
- Thêm hai cách dự báo đơn giản để làm mốc so sánh:
  - lấy giá trị của giờ trước;
  - lấy giá trị của cùng giờ ngày hôm trước hoặc tuần trước.
- Viết một số kiểm tra nhỏ cho cách chia dữ liệu, chuẩn hóa và ghép timestamp.

## Bước 3: Hoàn thiện VAR và dự báo một bước

- Kiểm tra ADF cho các biến và sai phân khi cần.
- Chọn bậc trễ VAR bằng AIC hoặc BIC.
- Bổ sung kiểm tra độ ổn định và phần dư của VAR.
- Dùng cùng một cách dự báo một bước cho VAR, XGBoost, LSTM và các mô hình cơ sở.
- Sau mỗi giờ, chỉ cập nhật bằng giá trị thực tế đã quan sát được.

## Bước 4: Huấn luyện XGBoost và LSTM

- Chọn tham số XGBoost bằng tập validation, không nhìn vào test.
- Giữ kiến trúc LSTM theo đề: `LSTM(64) -> LSTM(32) -> Dense(1)`.
- Dùng early stopping cho LSTM.
- Lưu lại bảng tuning, feature importance và lịch sử loss của LSTM.
- Chọn mô hình dựa trên validation rồi cố định tham số trước khi chạy test.

## Bước 5: Đánh giá dự báo 24 giờ

- Tách riêng dự báo một bước và dự báo lặp 24 giờ, không gọi chung là một loại
  kết quả.
- Trong dự báo lặp, không đưa phụ tải thực tế tương lai vào lịch sử của mô hình.
- Dùng cùng một quy tắc về weather cho cả VAR, XGBoost và LSTM.
- Báo cáo sai số chung và sai số ở từng khoảng cách dự báo từ 1 đến 24 giờ.

## Bước 6: Chạy test và hoàn thiện báo cáo

- Sau khi cố định mô hình, chạy tập test một lần.
- Lưu prediction theo timestamp, giá trị thật, giá trị dự báo và sai số.
- Lưu bảng RMSE, MAE, MAPE cho validation và test.
- Vẽ kết quả cho toàn bộ test và 14 ngày đầu.
- Trả lời sáu câu hỏi trong đề dựa trên số liệu thực tế.
- Kiểm tra lại để số liệu trong notebook, CSV và báo cáo khớp nhau.

## Thứ tự thực hiện

```text
Bước 1 -> kiểm tra lại
Bước 2 -> kiểm tra lại
Bước 3 -> kiểm tra lại
Bước 4 -> kiểm tra lại
Bước 5 -> kiểm tra lại
Bước 6 -> hoàn thiện
```

Sau mỗi bước sẽ báo cáo phần đã làm và phần còn vướng trước khi chuyển sang bước
tiếp theo.
