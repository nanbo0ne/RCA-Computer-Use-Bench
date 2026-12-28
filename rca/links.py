"""Shared, public model sources for Markdown, vector scorecards and offline pages."""

import json

from .roster import ROOT

SOURCES = json.loads((ROOT / "models/links.json").read_text("utf-8"))


def model_name(row):
    key = row.get("key")
    label = row["short"]
    return f"[{label}][model-{key}]" if key in SOURCES else label


def definitions():
    return [f"[model-{key}]: {url}" for key, url in SOURCES.items()]


def linked_template(view):
    """Embed the catalog at export time so opening a report never fetches it."""
    template = (ROOT / "views" / view).read_text("utf-8-sig")
    script = (ROOT / "views/model-links.js").read_text("utf-8")
    urls = json.dumps(SOURCES, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace("/*MODEL_LINKS*/", script.replace("/*URLS*/{}", urls))
