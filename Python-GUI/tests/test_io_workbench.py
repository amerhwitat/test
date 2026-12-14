import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from io_workbench import inspect_dataset, train_behavior_model, predict_behavior, UnsafeDatasetError

def test_train_and_predict_safe_tabular_mapping(tmp_path):
    p = tmp_path / "device_modes.csv"
    rows = ["temperature,mode"]
    for i in range(40):
        rows.append(f"{i},cold" if i < 20 else f"{i},warm")
    p.write_text("\\n".join(rows), encoding="utf-8")
    info = inspect_dataset(p)
    assert info["safety"] == "passed"
    model = train_behavior_model(p, "mode")
    result = predict_behavior(model, {"temperature": 35})
    assert result["target"] == "mode"
    assert result["predicted_output"] in {"cold", "warm"}
    assert "accuracy" in model["metrics"]

def test_refuse_training_predictions_file_even_if_renamed_content(tmp_path):
    p = tmp_path / "training_predictions.txt"
    p.write_text("a;b\\n1;2\\n" * 20, encoding="utf-8")
    with pytest.raises(UnsafeDatasetError):
        inspect_dataset(p)

def test_refuse_sensitive_key_columns(tmp_path):
    p = tmp_path / "examples.csv"
    p.write_text("public_key,target_hex\\nabc,123\\n" * 20, encoding="utf-8")
    with pytest.raises(UnsafeDatasetError):
        inspect_dataset(p)

def test_refuse_256_bit_hex_material(tmp_path):
    p = tmp_path / "examples.csv"
    secret_like = "a" * 64
    p.write_text("feature,label\\n" + "\\n".join(f"{secret_like},{i%2}" for i in range(20)), encoding="utf-8")
    with pytest.raises(UnsafeDatasetError):
        inspect_dataset(p)
