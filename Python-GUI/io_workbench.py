"""Safe black-box input/output behavior modeling for non-secret tabular datasets.

This approximates observed input/output behavior. It does not recover source code,
cryptographic secrets, wallet keys, credentials, or private system internals.
"""
from __future__ import annotations
import csv, io, json, math, re
from pathlib import Path
from typing import Any

class UnsafeDatasetError(ValueError):
    """Raised when a dataset appears to contain credentials or key material."""

_BLOCKED_FILES = {"training_predictions.txt", "btc.txt", "btc-mini.txt",
                  "burn-addresses-btc.txt", "burn-hex.txt", "burn-hex-alone.txt"}
_BLOCKED_HEADER = re.compile(
    r"(private.?key|secret.?key|mnemonic|seed.?phrase|\bwif\b|wallet.?key|"
    r"public.?key|pubkey|bitcoin.?address|target.?hex|input.?hex|predicted.?target)",
    re.I,
)
_HEX_SECRET = re.compile(r"(?i)(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
_PUBKEY = re.compile(r"(?i)(?<![0-9a-f])(?:04[0-9a-f]{128}|02[0-9a-f]{64}|03[0-9a-f]{64})(?![0-9a-f])")

def _read_rows(path: str | Path, max_bytes: int = 5_000_000, max_rows: int = 100_000):
    p = Path(path)
    if p.name.lower() in _BLOCKED_FILES:
        raise UnsafeDatasetError(f"{p.name} is excluded: it is a key/address/prediction dataset.")
    if not p.is_file() or p.stat().st_size > max_bytes:
        raise ValueError("Choose a local CSV/TSV file no larger than 5 MB.")
    content = p.read_text(encoding="utf-8-sig", errors="strict")
    sample = content[:8192]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\\t|")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(content), dialect=dialect)
    if not reader.fieldnames or len(reader.fieldnames) < 2:
        raise ValueError("Dataset needs a header and at least two columns.")
    headers = [str(h or "").strip() for h in reader.fieldnames]
    if any(not h for h in headers) or len(set(headers)) != len(headers):
        raise ValueError("Column names must be non-empty and unique.")
    if any(_BLOCKED_HEADER.search(h) for h in headers):
        raise UnsafeDatasetError("Sensitive cryptographic/key column detected; dataset refused.")
    rows = []
    for row in reader:
        if not row or all(v is None or not str(v).strip() for v in row.values()):
            continue
        clean = {k: (v or "").strip() for k, v in row.items()}
        joined = " ".join(clean.values())
        if _PUBKEY.search(joined) or _HEX_SECRET.search(joined):
            raise UnsafeDatasetError("Public-key or 256-bit hex material detected; dataset refused.")
        rows.append(clean)
        if len(rows) > max_rows:
            raise ValueError(f"Dataset exceeds {max_rows:,} rows.")
    if len(rows) < 12:
        raise ValueError("At least 12 complete examples are required for a train/test split.")
    return headers, rows

def inspect_dataset(path: str | Path) -> dict[str, Any]:
    headers, rows = _read_rows(path)
    return {"file": Path(path).name, "rows": len(rows), "columns": headers,
            "safety": "passed", "target_candidates": headers[1:]}

def _numeric(values):
    try:
        converted = [float(v) for v in values]
        if not all(math.isfinite(x) for x in converted):
            return None
        return converted
    except (TypeError, ValueError):
        return None

def train_behavior_model(path: str | Path, target_column: str, test_fraction: float = 0.2):
    """Fit a small decision-tree surrogate to safe observed I/O examples."""
    headers, rows = _read_rows(path)
    if target_column not in headers:
        raise ValueError("Select an output/target column from the dataset.")
    features = [h for h in headers if h != target_column]
    if not features:
        raise ValueError("At least one input column is required.")
    X = [{h: _coerce_feature(r[h]) for h in features} for r in rows]
    raw_y = [r[target_column] for r in rows]
    numeric_y = _numeric(raw_y)
    numeric_target = numeric_y is not None
    y = numeric_y if numeric_target else raw_y
    from sklearn.feature_extraction import DictVectorizer
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
    from sklearn.metrics import accuracy_score, mean_absolute_error, r2_score
    vectorizer = DictVectorizer(sparse=False)
    matrix = vectorizer.fit_transform(X)
    stratify = y if not numeric_target and len(set(y)) > 1 and min(y.count(v) for v in set(y)) >= 2 else None
    try:
        X_train, X_test, y_train, y_test = train_test_split(
            matrix, y, test_size=test_fraction, random_state=42, stratify=stratify)
    except ValueError:
        X_train, X_test, y_train, y_test = train_test_split(
            matrix, y, test_size=test_fraction, random_state=42)
    estimator = DecisionTreeRegressor(max_depth=8, min_samples_leaf=2, random_state=42) if numeric_target else DecisionTreeClassifier(max_depth=8, min_samples_leaf=2, random_state=42)
    estimator.fit(X_train, y_train)
    pred = estimator.predict(X_test)
    metrics = ({"mae": float(mean_absolute_error(y_test, pred)),
                "r2": float(r2_score(y_test, pred)) if len(y_test) > 1 else None}
               if numeric_target else {"accuracy": float(accuracy_score(y_test, pred))})
    return {"estimator": estimator, "vectorizer": vectorizer, "features": features,
            "target": target_column, "numeric_target": numeric_target,
            "metrics": metrics, "train_rows": len(y_train), "test_rows": len(y_test),
            "classes": list(map(str, getattr(estimator, "classes_", []))),
            "kind": "regression" if numeric_target else "classification"}

def _coerce_feature(value: str):
    try:
        number = float(value)
        if math.isfinite(number):
            return number
    except (TypeError, ValueError):
        pass
    return str(value)

def predict_behavior(model: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
    missing = [f for f in model["features"] if f not in inputs]
    if missing:
        raise ValueError("Missing input fields: " + ", ".join(missing))
    row = {f: _coerce_feature(str(inputs[f])) for f in model["features"]}
    matrix = model["vectorizer"].transform([row])
    value = model["estimator"].predict(matrix)[0]
    result = {"predicted_output": float(value) if model["numeric_target"] else str(value),
              "target": model["target"], "model_kind": model["kind"]}
    if not model["numeric_target"] and hasattr(model["estimator"], "predict_proba"):
        result["confidence"] = float(max(model["estimator"].predict_proba(matrix)[0]))
    return result
