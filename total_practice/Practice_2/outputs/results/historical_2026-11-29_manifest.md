# Run lịch sử 2026-11-29 — Dataset `a10`

Các artifacts dưới đây thuộc lần thực thi ngày 2026-11-29. Chúng được giữ để đối chiếu; không được ghi là output của workflow chỉnh sửa cho đến khi có một run mới.

| Artifact | Vai trò |
|---|---|
| `runs/2026-11-29_core_e01_e05_reference/Practice_2_Exercise.log` | Log thực thi gốc E01–E05 |
| `historical_2026-11-29_core_metrics.csv` | Bảng metrics được chép nguyên từ log gốc |
| `Model_Summary_Prac2_Exercise.txt` | Summary do notebook gốc xuất ra |
| `outputs/figures/05_forecast_comparison.png` | So sánh actual và forecast trên 41 tháng test |
| `outputs/figures/05_residual_diagnostics.png` | Chẩn đoán residual của ARIMA và SARIMA |

Thông số run được ghi trong log: 163 quan sát train (`1991-07` đến `2005-01`), 41 quan sát test (`2005-02` đến `2008-06`).

Kết luận lịch sử: SARIMA có RMSE thấp nhất (`1.491534`), nhưng Ljung–Box cho residual SARIMA vẫn có p-value dưới `0.05` tại lag 12 và 24; vì vậy không diễn giải residual là white noise hoàn toàn.
