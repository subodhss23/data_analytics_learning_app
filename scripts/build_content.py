#!/usr/bin/env python3
"""Validate the authored curriculum and build the app content bundle.

For every problem:
  1. Execute the canonical SQL against the CSV dataset with DuckDB.
  2. Execute the complete pandas solution with a read_csv shim.
  3. Normalize both results and require parity.
  4. Store the canonical expected result for the browser checker.

Run from the repository root:
  PYTHONPATH=/tmp/qf-deps python3 scripts/build_content.py
"""

from __future__ import annotations

import importlib.util
import json
import math
import numbers
import sys
from datetime import date, datetime
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
APP_CONTENT = ROOT / "app" / "src" / "content"
DATASETS = CONTENT / "datasets"
SPEC_PATH = Path(__file__).resolve().parent / "content_spec.py"

DATE_COLUMNS = {
    "saas_growth": {
        "accounts": ["trial_started_at", "converted_at", "created_at", "churned_at"],
        "subscriptions": ["started_at", "ended_at"],
        "events": ["occurred_at"],
        "support_tickets": ["opened_at", "resolved_at"],
    },
    "ecommerce": {
        "customers": ["signup_date"],
        "orders": ["order_date"],
        "returns": ["returned_at"],
    },
    "payments_risk": {
        "customers": ["signup_date"],
        "merchants": ["onboarded_at"],
        "transactions": ["created_at"],
        "chargebacks": ["opened_at"],
    },
    "city_services": {
        "requests": ["created_at", "closed_at"],
    },
    "campaign_performance": {
        "campaigns": ["start_date", "end_date"],
        "daily_spend": ["date"],
        "conversions": ["date"],
    },
    "care_operations": {
        "encounters": ["arrived_at", "triaged_at", "seen_at", "discharged_at"],
        "staffing": ["shift_date"],
    },
}


def load_spec():
    spec = importlib.util.spec_from_file_location("content_spec", SPEC_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def load_pandas_tables(dataset_id: str) -> dict[str, pd.DataFrame]:
    tables = {}
    date_map = DATE_COLUMNS.get(dataset_id, {})
    for path in sorted((DATASETS / dataset_id).glob("*.csv")):
        name = path.stem
        df = pd.read_csv(path)
        for col in date_map.get(name, []):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        tables[name] = df
    return tables


def duckdb_connection(dataset_id: str):
    con = duckdb.connect()
    for path in sorted((DATASETS / dataset_id).glob("*.csv")):
        name = path.stem
        safe_path = str(path).replace("'", "''")
        con.execute(
            f"CREATE OR REPLACE VIEW {name} AS "
            f"SELECT * FROM read_csv_auto('{safe_path}', header = true, auto_detect = true)"
        )
    return con


class PandasShim:
    """Proxy pandas but redirect read_csv('/data/x.csv') to the loaded table."""

    def __init__(self, tables: dict[str, pd.DataFrame]):
        self.tables = tables

    def __getattr__(self, name):
        return getattr(pd, name)

    def read_csv(self, path, **kwargs):
        stem = Path(str(path)).stem
        if stem in self.tables:
            return self.tables[stem].copy()
        raise FileNotFoundError(f"Dataset table not found for path: {path}")


def execute_pandas(code: str, tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    shim = PandasShim(tables)
    import builtins

    original_import = builtins.__import__

    def teaching_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name in {"pandas", "pd"}:
            return shim
        return original_import(name, globals, locals, fromlist, level)

    safe_builtins = dict(builtins.__dict__)
    safe_builtins["__import__"] = teaching_import
    namespace = {"pd": shim, "pandas": shim, "__builtins__": safe_builtins}
    exec(compile(code, "<pandas-solution>", "exec"), namespace)
    result = namespace.get("result")
    if not isinstance(result, pd.DataFrame):
        raise AssertionError("Pandas solution must assign a DataFrame to `result`")
    return result.copy()


def normalize_value(value):
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, (pd.Timestamp, datetime, date)):
        ts = pd.Timestamp(value)
        if pd.isna(ts):
            return None
        if ts.hour == 0 and ts.minute == 0 and ts.second == 0:
            return ts.strftime("%Y-%m-%d")
        return ts.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, (pd.Timedelta,)):
        return str(value)
    if hasattr(value, "item"):
        try:
            value = value.item()
        except Exception:
            pass
    if isinstance(value, bool):
        return bool(value)
    if isinstance(value, (int, float)):
        if isinstance(value, float):
            if math.isnan(value):
                return None
            return round(value, 4)
        return value
    text = str(value).strip()
    return text


def normalize_frame(df: pd.DataFrame, ordered: bool) -> pd.DataFrame:
    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]
    for col in out.columns:
        out[col] = out[col].map(normalize_value)
    if not ordered:
        out["_sort_key"] = out.apply(
            lambda row: tuple("" if v is None else str(v) for v in row), axis=1
        )
        out = out.sort_values("_sort_key").drop(columns=["_sort_key"])
    return out.reset_index(drop=True)


def values_equal(left, right, tolerance: float) -> bool:
    try:
        left_missing = pd.isna(left)
        right_missing = pd.isna(right)
        if left_missing and right_missing:
            return True
        if left_missing or right_missing:
            return False
    except (TypeError, ValueError):
        pass
    if left is None and right is None:
        return True
    if left is None or right is None:
        return False
    if isinstance(left, numbers.Number) and isinstance(right, numbers.Number):
        return math.isclose(float(left), float(right), abs_tol=tolerance, rel_tol=0)
    return str(left) == str(right)


def frames_equal(expected: pd.DataFrame, actual: pd.DataFrame, tolerance: float) -> tuple[bool, str]:
    if list(expected.columns) != list(actual.columns):
        return False, f"columns differ: expected {list(expected.columns)}, got {list(actual.columns)}"
    if len(expected) != len(actual):
        return False, f"row count differs: expected {len(expected)}, got {len(actual)}"
    for r in range(len(expected)):
        for c, col in enumerate(expected.columns):
            if not values_equal(expected.iloc[r, c], actual.iloc[r, c], tolerance):
                return False, (
                    f"cell differs at row {r}, column '{col}': "
                    f"expected {expected.iloc[r, c]!r}, got {actual.iloc[r, c]!r}"
                )
    return True, "ok"


def rows_for_json(df: pd.DataFrame):
    rows = []
    for row in df.itertuples(index=False, name=None):
        rows.append([normalize_value(v) for v in row])
    return rows


def build_problem(problem: dict) -> dict:
    dataset_id = problem["datasetId"]
    tables = load_pandas_tables(dataset_id)
    con = duckdb_connection(dataset_id)
    try:
        sql_df = con.execute(problem["sql"]).df()
    finally:
        con.close()
    pandas_df = execute_pandas(problem["pandas"], tables)

    ordered = problem.get("ordered", True)
    tolerance = problem.get("numericTolerance", 0.001)
    expected = normalize_frame(sql_df, ordered)
    actual = normalize_frame(pandas_df, ordered)
    ok, message = frames_equal(expected, actual, tolerance)
    if not ok:
        print(f"\nSQL/PANDAS MISMATCH: {problem['slug']}")
        print(message)
        print("\nSQL head:\n", expected.head(12).to_string())
        print("\nPandas head:\n", actual.head(12).to_string())
        raise SystemExit(1)

    # A starter that already passes teaches nothing. Validate that both starters
    # are genuinely incomplete before publishing the problem.
    starter_tables = load_pandas_tables(dataset_id)
    starter_con = duckdb_connection(dataset_id)
    starter_frames = []
    try:
        starter_frames.append(("sql", starter_con.execute(problem["starter"]["sql"]).df()))
    except Exception:
        pass
    finally:
        starter_con.close()
    try:
        starter_frames.append(("pandas", execute_pandas(problem["starter"]["pandas"], starter_tables)))
    except Exception:
        pass
    for starter_route, starter_df in starter_frames:
        passes, _ = frames_equal(
            expected,
            normalize_frame(starter_df, ordered),
            tolerance,
        )
        if passes:
            raise SystemExit(
                f"Starter for {problem['slug']} ({starter_route}) already passes. "
                "Make the starter intentionally incomplete."
            )

    checks = [
        {"id": "runs", "label": "Code runs without an error", "required": True},
        {"id": "columns", "label": "Returns the required columns", "required": True},
        {"id": "row_count", "label": "Returns the expected number of rows", "required": True},
        {"id": "values", "label": "Values match the expected result", "required": True},
    ]
    if ordered:
        checks.append({"id": "order", "label": "Rows are in the expected order", "required": True})

    built = {k: v for k, v in problem.items() if k not in {"sql", "pandas"}}
    built["solution"] = {
        "sql": problem["sql"].strip() + "\n",
        "pandas": problem["pandas"].strip() + "\n",
        "explanation": problem["explanation"],
    }
    built["checks"] = checks
    built["expected"] = {
        "columns": list(expected.columns),
        "rows": rows_for_json(expected),
        "ordered": ordered,
        "numericTolerance": tolerance,
    }
    print(
        f"  ✓ {problem['slug']:<30} {len(expected):>4} rows  "
        f"{len(expected.columns)} cols  {problem['difficulty']}"
    )
    return built


def build() -> dict:
    spec = load_spec()
    modules = []
    for module in spec.MODULES:
        built_module = {k: v for k, v in module.items() if k != "problems"}
        built_module["problems"] = [build_problem(p) for p in module["problems"]]
        modules.append(built_module)

    payload = {
        "contentVersion": spec.CONTENT_VERSION,
        "modules": modules,
        "projects": spec.PROJECTS,
        "datasets": json.loads((CONTENT / "datasets.json").read_text(encoding="utf-8")),
    }

    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    (CONTENT / "curriculum.json").write_text(text, encoding="utf-8")
    APP_CONTENT.mkdir(parents=True, exist_ok=True)
    (APP_CONTENT / "curriculum.json").write_text(text, encoding="utf-8")

    problem_count = sum(len(m["problems"]) for m in modules)
    lesson_count = sum(len(m["lessons"]) for m in modules)
    print(f"\nBuilt {len(modules)} modules, {lesson_count} lessons, {problem_count} problems.")
    print(f"Wrote {CONTENT / 'curriculum.json'} and app content bundle.")
    return payload


if __name__ == "__main__":
    try:
        build()
    except Exception as exc:
        print(f"\nBuild failed: {exc}", file=sys.stderr)
        raise
