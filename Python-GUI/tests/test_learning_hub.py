import sys
import json
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import learning_hub

def test_user_feedback_persists_with_provenance(tmp_path):
    store = learning_hub.LearningStore(tmp_path / "learning.json")
    store.add_feedback("What is a GRU?", "A gated recurrent unit.", True)
    data = store.snapshot()
    assert data["user_feedback"][0]["source"] == "user_feedback"
    assert data["user_feedback"][0]["correction"] == "A gated recurrent unit."

def test_rejects_secret_like_content(tmp_path):
    store = learning_hub.LearningStore(tmp_path / "learning.json")
    with pytest.raises(ValueError):
        store.add_feedback("Question", "password=supersecret")

def test_prediction_review_reports_accuracy(tmp_path):
    store = learning_hub.LearningStore(tmp_path / "learning.json")
    store.add_prediction_review({"temperature": 22}, "warm", "warm")
    store.add_prediction_review({"temperature": 4}, "warm", "cold")
    result = learning_hub.review_prediction_history(store)
    assert result["examples"] == 2
    assert result["accuracy"] == 0.5

def test_web_search_saves_source_attribution(tmp_path, monkeypatch):
    store = learning_hub.LearningStore(tmp_path / "learning.json")
    item = store.add_web_knowledge("Python", "A programming language.", "https://en.wikipedia.org/wiki/Python")
    assert item["review_status"] == "unreviewed"
    assert store.snapshot()["web_knowledge"][0]["source_url"].startswith("https://")

def test_address_lookup_normalizes_results(monkeypatch):
    monkeypatch.setattr(learning_hub, "_http_json", lambda url: [
        {"display_name": "Amman, Jordan", "lat": "31.95", "lon": "35.91", "type": "city", "osm_type": "relation", "osm_id": 1}
    ])
    result = learning_hub.lookup_address("Amman, Jordan")
    assert result[0]["display_name"] == "Amman, Jordan"
    assert result[0]["latitude"] == "31.95"

def test_seeded_knowledge_and_local_retrieval(tmp_path):
    store = learning_hub.LearningStore(tmp_path / "learning.json")
    results = learning_hub.search_local_knowledge(store, "Tkinter GUI event loop")
    assert results
    assert results[0]["title"] == "Tkinter GUI"
