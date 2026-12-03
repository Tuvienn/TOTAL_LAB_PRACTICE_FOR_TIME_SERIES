# Hoàn tất baseline cho Bước 3

## Lần chạy

- Log: `run/final/validation_baselines_20261202_194100.log`
- Chỉ dùng Train và Validation; không có Test metric.
- Validation có 5.258 target `load` quan sát được.

## Kết quả Validation

| Model | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Persistence | 1.115,522 | 1.507,177 | 3,911% |
| Seasonal Naive 24h | 2.429,494 | 3.507,533 | 8,434% |
| Seasonal Naive 168h | 2.571,872 | 3.663,185 | 8,868% |

## So sánh với các model đã chạy

| Model | RMSE Validation |
|---|---:|
| XGBoost | 496,096 |
| LSTM | 605,544 |
| VAR | 731,916 |
| Persistence | 1.507,177 |
| Seasonal Naive 24h | 3.507,533 |
| Seasonal Naive 168h | 3.663,185 |

Cả VAR, XGBoost và LSTM đều tốt hơn các baseline trên cùng Validation. XGBoost
đang có RMSE thấp nhất.

## Files đã lưu

- `outputs/step3/baseline_validation_metrics.csv`
- `outputs/step3/baseline_validation_predictions.csv`
- `outputs/step3/baseline_validation_summary.json`

Bước 3 hiện đã có VAR, XGBoost, LSTM và ba baseline trên cùng tập Validation.
Test vẫn chưa được dùng.
