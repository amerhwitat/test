"""Auditable, opt-in learning and public reference lookup for Chimera Python-GUI.

Knowledge is stored locally as JSON. Internet material is source-attributed and never
executed. The module deliberately rejects credentials and cryptocurrency key material.
"""
from __future__ import annotations
import json
import re
import time
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

SCHEMA_VERSION = 1
_NOMINATIM_LOCK = threading.Lock()
_NOMINATIM_LAST_REQUEST = 0.0
DEFAULT_KNOWLEDGE = [
    {"topic": "Python standard library", "content": "Python's standard library includes pathlib for filesystem paths, json for structured data, urllib for HTTP requests, and unittest/pytest-compatible test patterns.", "source_url": "https://docs.python.org/3/library/", "source_type": "official documentation"},
    {"topic": "Tkinter GUI", "content": "Tkinter is Python's standard interface to Tcl/Tk. Long-running network and training work should run outside the UI event loop, with results marshalled back to the UI thread.", "source_url": "https://docs.python.org/3/library/tkinter.html", "source_type": "official documentation"},
    {"topic": "JSON persistence", "content": "JSON stores structured text data. Applications should validate schemas, write atomically through a temporary file, and preserve provenance and timestamps.", "source_url": "https://docs.python.org/3/library/json.html", "source_type": "official documentation"},
    {"topic": "Supervised learning", "content": "Supervised learning fits a model from labeled examples. Keep training and held-out evaluation data separate; metrics only describe the evaluated dataset and distribution.", "source_url": "https://scikit-learn.org/stable/supervised_learning.html", "source_type": "official documentation"},
    {"topic": "Decision trees", "content": "Decision trees can model classification and regression. Constrain depth and leaf sizes to reduce overfitting, and evaluate on held-out examples.", "source_url": "https://scikit-learn.org/stable/modules/tree.html", "source_type": "official documentation"},
    {"topic": "PyTorch", "content": "PyTorch provides tensor operations, automatic differentiation, neural-network modules, and optimization tools for training models.", "source_url": "https://pytorch.org/docs/stable/index.html", "source_type": "official documentation"},
    {"topic": "Wikipedia API", "content": "Wikipedia exposes a MediaWiki Action API and REST summary endpoints. Retrieved summaries should retain their page URLs and be checked against authoritative primary sources.", "source_url": "https://www.mediawiki.org/wiki/API:Main_page", "source_type": "official documentation"},
    {"topic": "OpenStreetMap geocoding", "content": "Nominatim provides OpenStreetMap-based geocoding. Clients must follow its usage policy, identify themselves, limit request frequency, and attribute OpenStreetMap data.", "source_url": "https://operations.osmfoundation.org/policies/nominatim/", "source_type": "official service policy"},
]
_SECRET_PATTERNS = (
    re.compile(r"(?i)\b(?:password|passwd|api[_ -]?key|access[_ -]?token|secret[_ -]?key)\s*[:=]\s*\S+"),
    re.compile(r"(?i)\b(?:[5KL][1-9A-HJ-NP-Za-km-z]{50,51}|[13][1-9A-HJ-NP-Za-km-z]{25,34}|bc1[ac-hj-np-z02-9]{11,71})\b"),
    re.compile(r"(?i)(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])"),
    re.compile(r"(?i)(?<![0-9a-f])(?:04[0-9a-f]{128}|02[0-9a-f]{64}|03[0-9a-f]{64})(?![0-9a-f])"),
)

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

def _safe_text(value: str, limit: int = 8000) -> str:
    value = str(value).strip()
    if not value or len(value) > limit:
        raise ValueError(f"Text must contain 1–{limit} characters.")
    if any(pattern.search(value) for pattern in _SECRET_PATTERNS):
        raise ValueError("This text resembles credentials or cryptographic key/address material and was not stored.")
    return value

class LearningStore:
    """Small local JSON knowledge store with provenance and bounded growth."""
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"schema_version": SCHEMA_VERSION, "updated_at": _now(),
                         "curated_knowledge": DEFAULT_KNOWLEDGE.copy(),
                         "user_feedback": [], "web_knowledge": [], "prediction_reviews": [],
                         "address_queries": []})

    def _read(self) -> dict[str, Any]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Learning database is unreadable: {exc}") from exc
        if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("Unsupported learning database schema.")
        data.setdefault("curated_knowledge", DEFAULT_KNOWLEDGE.copy())
        for key in ("curated_knowledge", "user_feedback", "web_knowledge", "prediction_reviews", "address_queries"):
            if not isinstance(data.get(key), list):
                raise ValueError(f"Invalid learning database section: {key}")
        return data

    def _write(self, data: dict[str, Any]) -> None:
        data["updated_at"] = _now()
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    def snapshot(self) -> dict[str, Any]:
        return self._read()

    def add_feedback(self, question: str, correction: str, accepted: bool = True) -> dict[str, Any]:
        question, correction = _safe_text(question, 2000), _safe_text(correction, 8000)
        data = self._read()
        item = {"question": question, "correction": correction, "accepted": bool(accepted),
                "source": "user_feedback", "created_at": _now()}
        data["user_feedback"].append(item)
        data["user_feedback"] = data["user_feedback"][-5000:]
        self._write(data)
        return item

    def add_web_knowledge(self, title: str, summary: str, url: str) -> dict[str, Any]:
        title, summary = _safe_text(title, 500), _safe_text(summary, 6000)
        if not url.startswith("https://") or len(url) > 2000:
            raise ValueError("Only HTTPS source URLs are accepted.")
        data = self._read()
        key = url.rstrip("/")
        item = {"title": title, "summary": summary, "source_url": key,
                "retrieved_at": _now(), "source_type": "Wikipedia REST summary",
                "review_status": "unreviewed"}
        data["web_knowledge"] = [x for x in data["web_knowledge"] if x.get("source_url") != key]
        data["web_knowledge"].append(item)
        data["web_knowledge"] = data["web_knowledge"][-2000:]
        self._write(data)
        return item

    def add_prediction_review(self, inputs: dict, predicted: Any, actual: Any) -> dict[str, Any]:
        if not isinstance(inputs, dict) or len(inputs) > 100:
            raise ValueError("Inputs must be a small JSON object.")
        safe_inputs = {str(k)[:100]: _safe_text(str(v), 1000) for k, v in inputs.items()}
        predicted, actual = _safe_text(str(predicted), 1000), _safe_text(str(actual), 1000)
        data = self._read()
        item = {"inputs": safe_inputs, "predicted_output": predicted, "observed_output": actual,
                "match": predicted == actual, "created_at": _now(),
                "source": "user_verified_prediction_outcome"}
        data["prediction_reviews"].append(item)
        data["prediction_reviews"] = data["prediction_reviews"][-5000:]
        self._write(data)
        return item

    def approve_web_knowledge(self, source_url: str) -> bool:
        """Explicitly approve one source-linked web item for a later training export."""
        if not source_url.startswith("https://"):
            raise ValueError("Only HTTPS source URLs are accepted.")
        data = self._read()
        for item in data["web_knowledge"]:
            if item.get("source_url") == source_url.rstrip("/"):
                item["review_status"] = "user_reviewed"
                item["reviewed_at"] = _now()
                self._write(data)
                return True
        return False

    def export_training_corpus(self, destination: str | Path) -> dict[str, Any]:
        """Export only curated, user-corrected, and explicitly reviewed knowledge."""
        data = self._read()
        blocks = []
        for item in data["curated_knowledge"]:
            blocks.append(("CURATED: " + str(item.get("topic", "Reference")),
                           _safe_text(item.get("content", "")),
                           str(item.get("source_url", ""))))
        for item in data["user_feedback"]:
            if item.get("accepted"):
                blocks.append(("USER CORRECTION: " + _safe_text(item.get("question", ""), 2000),
                               _safe_text(item.get("correction", "")), "user_feedback"))
        for item in data["web_knowledge"]:
            if item.get("review_status") == "user_reviewed":
                blocks.append(("WEB REFERENCE: " + _safe_text(item.get("title", ""), 500),
                               _safe_text(item.get("summary", ""), 6000),
                               str(item.get("source_url", ""))))
        for item in data["prediction_reviews"]:
            blocks.append(("VERIFIED I/O OUTCOME",
                           "Input: " + json.dumps(item.get("inputs", {}), ensure_ascii=False)
                           + "; predicted output: " + str(item.get("predicted_output"))
                           + "; observed output: " + str(item.get("observed_output")),
                           "user_verified_prediction_outcome"))
        content = "\n\n".join(f"### {title}\nSource: {source}\n\n{body}" for title, body, source in blocks)
        if len(content) < 100:
            raise ValueError("There is not enough reviewed knowledge to prepare a training corpus.")
        target = Path(destination)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_text(content + "\n", encoding="utf-8")
        tmp.replace(target)
        return {"path": str(target), "characters": len(content), "records": len(blocks),
                "included_web_sources": sum(1 for x in data["web_knowledge"] if x.get("review_status") == "user_reviewed"),
                "excluded_unreviewed_web_sources": sum(1 for x in data["web_knowledge"] if x.get("review_status") != "user_reviewed")}

    def add_address_query(self, query: str, results: list[dict[str, Any]]) -> None:
        # Address lookups can reveal sensitive location interests; retain only if explicitly invoked.
        query = _safe_text(query, 500)
        data = self._read()
        data["address_queries"].append({"query": query, "results": results[:5], "queried_at": _now(),
                                        "source": "OpenStreetMap Nominatim"})
        data["address_queries"] = data["address_queries"][-500:]
        self._write(data)

def _http_json(url: str, timeout: int = 12) -> Any:
    request = Request(url, headers={"User-Agent": "ChimeraPythonGUI/1.0 (public reference lookup)",
                                    "Accept": "application/json"})
    with urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"Public service returned HTTP {response.status}.")
        raw = response.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError("Public response exceeded the 1 MB safety limit.")
    return json.loads(raw.decode("utf-8"))

def search_public_knowledge(query: str) -> list[dict[str, str]]:
    """Search Wikipedia and return source-linked summaries; caller chooses what to save."""
    query = _safe_text(query, 300)
    search_url = "https://en.wikipedia.org/w/api.php?" + urlencode({
        "action": "query", "list": "search", "srsearch": query, "format": "json",
        "srlimit": 5, "utf8": 1})
    hits = _http_json(search_url).get("query", {}).get("search", [])
    results = []
    for hit in hits[:5]:
        title = str(hit.get("title", ""))[:300]
        if not title:
            continue
        summary_url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(title.replace(" ", "_"), safe="")
        try:
            page = _http_json(summary_url)
            extract = str(page.get("extract", "")).strip()
            page_url = page.get("content_urls", {}).get("desktop", {}).get("page")
            if extract and page_url and page_url.startswith("https://"):
                results.append({"title": title, "summary": extract[:5000], "url": page_url})
        except Exception:
            continue
        time.sleep(0.1)
    return results

def lookup_address(query: str) -> list[dict[str, Any]]:
    """Geocode using Nominatim while respecting its one-request-per-second public policy."""
    global _NOMINATIM_LAST_REQUEST
    query = _safe_text(query, 300)
    with _NOMINATIM_LOCK:
        wait = 1.1 - (time.monotonic() - _NOMINATIM_LAST_REQUEST)
        if wait > 0:
            time.sleep(wait)
        _NOMINATIM_LAST_REQUEST = time.monotonic()
    url = "https://nominatim.openstreetmap.org/search?" + urlencode({
        "q": query, "format": "jsonv2", "addressdetails": 1, "limit": 5})
    rows = _http_json(url)
    return [{"display_name": str(x.get("display_name", ""))[:1000],
             "latitude": x.get("lat"), "longitude": x.get("lon"),
             "type": x.get("type"), "osm_type": x.get("osm_type"),
             "osm_id": x.get("osm_id"),
             "source_url": "https://www.openstreetmap.org/"} for x in rows[:5]]

def search_local_knowledge(store: LearningStore, query: str, limit: int = 8) -> list[dict[str, Any]]:
    """Retrieve relevant curated, user-corrected, and source-linked records by keyword overlap."""
    query = _safe_text(query, 300)
    terms = set(re.findall(r"[a-z0-9_]{2,}", query.casefold()))
    data = store.snapshot()
    candidates = []
    for section, body_key in (("curated_knowledge", "content"),
                              ("user_feedback", "correction"),
                              ("web_knowledge", "summary")):
        for item in data[section]:
            body = str(item.get(body_key, ""))
            title = str(item.get("topic", item.get("title", item.get("question", ""))))
            haystack = (title + " " + body).casefold()
            score = sum(1 for term in terms if term in haystack)
            if score:
                candidates.append({"title": title, "content": body,
                                   "source": item.get("source_url", item.get("source", section)),
                                   "review_status": item.get("review_status", "user_feedback" if section == "user_feedback" else "curated"),
                                   "relevance": score})
    return sorted(candidates, key=lambda x: (-x["relevance"], x["title"]))[:max(1, min(int(limit), 20))]

def review_prediction_history(store: LearningStore) -> dict[str, Any]:
    """Summarize verified prediction outcomes; never changes a model without retraining."""
    reviews = store.snapshot()["prediction_reviews"]
    if not reviews:
        return {"examples": 0, "accuracy": None, "recommendation": "Collect verified outcomes first."}
    matches = sum(bool(x.get("match")) for x in reviews)
    return {"examples": len(reviews), "matches": matches,
            "accuracy": matches / len(reviews),
            "recommendation": "Use reviewed, non-sensitive examples in a fresh train/validation split."}
