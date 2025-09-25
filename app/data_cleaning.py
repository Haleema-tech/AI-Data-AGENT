from __future__ import annotations

import math
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence, Tuple


_NUMERIC_LIKE = re.compile(r"^[-+]?\d{1,3}(?:[,_\s]?\d{3})*(?:\.\d+)?$|^[-+]?\d*(?:\.\d+)$")


def normalize_column_name(name: Optional[str], index: int) -> str:
    if not name or not name.strip():
        return f"col_{index+1}"
    cleaned = re.sub(r"\s+", "_", name.strip().lower())
    cleaned = re.sub(r"[^0-9a-zA-Z_]+", "_", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    return cleaned or f"col_{index+1}"


def dedupe_column_names(names: Sequence[str]) -> Tuple[List[str], Dict[str, str]]:
    seen: Dict[str, int] = {}
    result: List[str] = []
    mapping: Dict[str, str] = {}
    for idx, n in enumerate(names):
        base = normalize_column_name(n, idx)
        count = seen.get(base, 0)
        seen[base] = count + 1
        name = base if count == 0 else f"{base}_{count+1}"
        result.append(name)
        mapping[name] = n or f"col_{idx+1}"
    return result, mapping


def try_parse_date(value: Any) -> Optional[str]:
    if value in (None, ""):  # treat empty as missing
        return None
    if isinstance(value, (datetime,)):
        return value.date().isoformat()
    s = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except Exception:
            continue
    return None


def coerce_numeric(value: Any) -> Optional[float]:
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        if isinstance(value, float) and math.isnan(value):
            return None
        return float(value)
    s = str(value).strip().replace(",", "").replace("_", "")
    if _NUMERIC_LIKE.match(s):
        try:
            return float(s)
        except Exception:
            return None
    return None


def clean_cell(value: Any) -> Any:
    if isinstance(value, str):
        v = value.strip()
        if v == "":
            return None
        num = coerce_numeric(v)
        if num is not None:
            return num
        dt = try_parse_date(v)
        if dt is not None:
            return dt
        return v
    if isinstance(value, float) and math.isnan(value):
        return None
    return value


def clean_rows(rows: Sequence[Sequence[Any]]) -> Tuple[List[List[Any]], Dict[str, Any]]:
    cleaned: List[List[Any]] = []
    missing_count = 0
    for row in rows:
        new_row: List[Any] = []
        for v in row:
            cv = clean_cell(v)
            if cv is None:
                missing_count += 1
            new_row.append(cv)
        cleaned.append(new_row)
    warnings = {}
    if missing_count > 0:
        warnings["missing_values"] = missing_count
    return cleaned, warnings


def detect_column_kinds(columns: Sequence[str], rows: Sequence[Sequence[Any]]) -> Dict[str, str]:
    kinds: Dict[str, str] = {}
    for col_idx, col in enumerate(columns):
        values = [r[col_idx] for r in rows if len(r) > col_idx]
        nums = sum(1 for v in values if isinstance(v, (int, float)) and v is not None)
        dates = sum(1 for v in values if isinstance(v, str) and re.match(r"^\d{4}-\d{2}-\d{2}$", v or ""))
        if dates >= nums and dates > 0:
            kinds[col] = "date"
        elif nums > 0:
            kinds[col] = "numeric"
        else:
            kinds[col] = "categorical"
    return kinds


