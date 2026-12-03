# E01 — Dữ liệu và train/test split

Dataset a10.csv có 204 quan sát theo tháng, từ 1991-07 đến 2008-06. Time index có tần suất MS, không có giá trị thiếu, timestamp trùng hoặc tháng bị khuyết.

Chuỗi được chia theo thời gian:

| Phần | Số quan sát | Khoảng thời gian |
|---|---:|---|
| Train | 163 | 1991-07 đến 2005-01 |
| Test | 41 | 2005-02 đến 2008-06 |

Test được giữ lại cho forecast evaluation ở E05; E02–E04 chỉ dùng train.

- [Validation](../../runs/2026-12-04_core_e01_e05/validation.md)
- [Figure chuỗi gốc](../../runs/2026-12-04_core_e01_e05/figures/01_original_time_series.png)
