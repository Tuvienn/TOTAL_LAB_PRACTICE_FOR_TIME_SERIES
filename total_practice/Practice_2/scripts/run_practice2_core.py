#!/usr/bin/env python3
"""Run the E01-E05 notebook into a self-contained run directory."""

from __future__ import annotations

import argparse
import importlib
from importlib import metadata
import os
from pathlib import Path
import re
import sys
import traceback


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "Practice_2_Exercise.ipynb"
RAW_DATA_PATH = PROJECT_ROOT / "datasets" / "raw" / "a10.csv"
REQUIRED_MODULES = (
    "numpy",
    "pandas",
    "matplotlib",
    "sklearn",
    "statsmodels",
    "nbclient",
    "nbformat",
    "ipykernel",
    "jupyter_client",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Execute Practice 2 E01-E05 without overwriting existing outputs."
    )
    parser.add_argument(
        "--run-id",
        required=True,
        help="Unique run name using only letters, digits, hyphens, and underscores.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=900,
        help="Notebook execution timeout in seconds (default: 900).",
    )
    parser.add_argument(
        "--kernel-name",
        default="practice2_core",
        help="Registered Jupyter kernel to execute (default: practice2_core).",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Validate environment and inputs without creating a run or fitting models.",
    )
    return parser.parse_args()


def validate_run_id(run_id: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise ValueError(
            "run-id may contain only letters, digits, hyphens, and underscores."
        )


def verify_prerequisites(kernel_name: str) -> list[str]:
    missing = [name for name in REQUIRED_MODULES if importlib.util.find_spec(name) is None]
    if missing:
        missing_text = ", ".join(missing)
        raise RuntimeError(
            f"Missing Python packages: {missing_text}. Install the project dependencies "
            "before running this script."
        )
    if not NOTEBOOK_PATH.is_file():
        raise FileNotFoundError(f"Notebook not found: {NOTEBOOK_PATH}")
    if not RAW_DATA_PATH.is_file():
        raise FileNotFoundError(f"Dataset not found: {RAW_DATA_PATH}")
    from jupyter_client.kernelspec import KernelSpecManager

    try:
        kernel_spec = KernelSpecManager().get_kernel_spec(kernel_name)
    except Exception as error:
        raise RuntimeError(
            f"Jupyter kernel not found: {kernel_name}. Install it with "
            f"python -m ipykernel install --user --name {kernel_name}."
        ) from error

    kernel_launcher = Path(kernel_spec.argv[0]).expanduser()
    kernel_python = kernel_launcher.resolve()
    active_python = Path(sys.executable).resolve()
    if kernel_python != active_python:
        raise RuntimeError(
            f"Kernel {kernel_name} uses {kernel_python}, but the active environment "
            f"uses {active_python}. Activate the intended virtual environment and "
            "register its kernel again."
        )
    return [
        f"Python: {sys.version.split()[0]}",
        f"Kernel: {kernel_name} ({kernel_launcher})",
        *[
            f"{name}: {metadata.version(name)}"
            for name in (
                "numpy",
                "pandas",
                "matplotlib",
                "scikit-learn",
                "statsmodels",
                "nbclient",
                "nbformat",
            )
        ],
    ]


def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def main() -> int:
    args = parse_args()
    try:
        validate_run_id(args.run_id)
        environment_lines = verify_prerequisites(args.kernel_name)
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        print(f"Preflight failed: {error}", file=sys.stderr)
        return 2

    if args.check_only:
        print("Preflight passed. No run directory was created.")
        print("\n".join(environment_lines))
        return 0

    run_dir = PROJECT_ROOT / "runs" / args.run_id
    if run_dir.exists():
        raise FileExistsError(
            f"Run directory already exists: {run_dir}. Choose a new --run-id."
        )

    run_dir.mkdir(parents=True)
    runner_log = run_dir / "runner.log"
    write_text(
        run_dir / "environment.txt",
        "\n".join(environment_lines) + "\n",
    )
    write_text(
        runner_log,
        "Starting Practice 2 E01-E05 execution\n"
        f"Run ID: {args.run_id}\n"
        f"Notebook: {NOTEBOOK_PATH.relative_to(PROJECT_ROOT)}\n"
        f"Kernel: {args.kernel_name}\n"
        f"Timeout: {args.timeout} seconds\n",
    )

    source_path = str(PROJECT_ROOT / "src")
    previous_pythonpath = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = (
        source_path if not previous_pythonpath else f"{source_path}{os.pathsep}{previous_pythonpath}"
    )
    os.environ["PRACTICE_2_RUN_DIR"] = str(run_dir)

    try:
        import nbformat
        from nbclient import NotebookClient

        notebook = nbformat.read(NOTEBOOK_PATH, as_version=4)
        client = NotebookClient(
            notebook,
            timeout=args.timeout,
            kernel_name=args.kernel_name,
            allow_errors=False,
            resources={"metadata": {"path": str(PROJECT_ROOT)}},
        )
        client.execute(cwd=str(PROJECT_ROOT))
        with runner_log.open("a", encoding="utf-8") as handle:
            handle.write("Notebook execution completed successfully.\n")
        print(f"Completed: {run_dir.relative_to(PROJECT_ROOT)}")
        return 0
    except Exception:
        with runner_log.open("a", encoding="utf-8") as handle:
            handle.write("Execution failed.\n")
            handle.write(traceback.format_exc())
        print(
            f"Execution failed. See {runner_log.relative_to(PROJECT_ROOT)}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
