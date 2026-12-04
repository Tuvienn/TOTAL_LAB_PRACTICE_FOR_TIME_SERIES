# Scripts

`run_practice2_core.py` chạy notebook E01–E05 vào một thư mục run riêng. Script không ghi đè notebook nguồn, figures, results hoặc log cũ.

Trước khi chạy, đứng tại thư mục Practice 2 và kiểm tra môi trường:

```bash
python3 scripts/run_practice2_core.py --run-id preflight_2026_12_04 --check-only
```

Nếu preflight báo thiếu package, cài dependency trong môi trường Python bạn sẽ dùng để chạy:

```bash
python3 -m pip install -e \".[dev]\"
```

Đăng ký kernel của chính virtual environment:

~~~bash
python -m ipykernel install --user --name practice2_core --display-name "Python (Practice 2)"
~~~

Khi preflight đạt, chạy workflow với một run ID mới:

```bash
python scripts/run_practice2_core.py --run-id core_rerun_01
```

Artifacts sẽ được lưu trong `runs/<run_id>/`: `runner.log`, `Practice_2_Exercise.log`, `environment.txt`, figures và results.

## E06 — AirPassengers

Kiểm tra môi trường trước:

~~~bash
python scripts/run_practice2_advanced.py --run-id preflight_e06_2026_12_04 --check-only
~~~

Chạy notebook E06:

~~~bash
python scripts/run_practice2_advanced.py --run-id advanced_e06_rerun_01
~~~

Run E06 lưu log, figures và các bảng CSV trong runs/<run_id>/. Script không ghi đè artifacts hiện có.
