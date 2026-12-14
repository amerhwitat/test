from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_curated_knowledge_covers_requested_domains():
    text=(ROOT/"knowledge_base"/"CHIMERA_MODEL_KNOWLEDGE.md").read_text(encoding="utf-8").lower()
    for topic in ("cryptography","bitcoin","cnn","rnn","lstm","gru","transformers","machine-learning","cybersecurity","networking","database"):
        assert topic in text
    assert "not chatgpt" in text or "not chatgpt's" in text
