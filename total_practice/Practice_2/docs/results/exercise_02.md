# E02 — ADF trên chuỗi train gốc

ADF được thực hiện trên 163 quan sát train với alpha = 0.05, regression = c và autolag = AIC.

| ADF statistic | p-value | Kết luận |
|---:|---:|---|
| 2.230893 | 0.998907 | Chưa bác bỏ H0; chuỗi gốc không dừng |

Kết quả này phù hợp với EDA: trung bình và biên độ chuỗi đều tăng theo thời gian.

- [Notebook nguồn](../../notebooks/Practice_2_Exercise.ipynb)
- [Notebook log](../../runs/2026-12-04_core_e01_e05/Practice_2_Exercise.log)
