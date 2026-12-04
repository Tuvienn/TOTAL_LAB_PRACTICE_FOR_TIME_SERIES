# E03 — Biến đổi log và sai phân

Sai phân bậc 1 trên thang đo gốc chưa đủ để đưa chuỗi về trạng thái dừng. Sau biến đổi log và sai phân bậc 1, ADF cho bằng chứng dừng.

| Chuỗi | ADF statistic | p-value | Kết luận |
|---|---:|---:|---|
| Sai phân bậc 1 trên thang gốc | -1.706074 | 0.427986 | Chưa bác bỏ H0 |
| Log + sai phân bậc 1 | -3.659486 | 0.004720 | Bác bỏ H0 |

Vì vậy E04/E05 sử dụng log(train) với d = 1. Thành phần mùa vụ còn lại được kiểm tra riêng.

- [Figure sai phân thang gốc](../../runs/2026-12-04_core_e01_e05/figures/02_first_differenced_series.png)
- [Figure log + sai phân](../../runs/2026-12-04_core_e01_e05/figures/02_log_first_differenced_series.png)
