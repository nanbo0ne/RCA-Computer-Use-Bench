"""Check the shipped model links and visuals without visiting remote sites."""

import re
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree

from rca.charts import chart_table, score_bar
from rca.data import load
from rca.links import SOURCES
from rca.roster import MODELS, ROOT


class ModelLinks(unittest.TestCase):
    def test_catalog_and_markdown(self):
        self.assertEqual(SOURCES.keys(), MODELS.keys())
        self.assertEqual(len(set(SOURCES.values())), len(MODELS))
        for url in SOURCES.values():
            parts = urlsplit(url)
            self.assertEqual(parts.scheme, "https")
            self.assertIn(parts.netloc, {"huggingface.co", "developers.openai.com", "api-docs.deepseek.com"})
            self.assertNotIn("/resolve/", parts.path)
        for filename in ("README.md", "models/README.md", "results/README.md", "METHODOLOGY.md", "REPRODUCE.md"):
            text = (ROOT / filename).read_text("utf-8")
            definitions = dict(re.findall(r"^\[model-([^\]]+)\]: (\S+)$", text, re.M))
            used = set(re.findall(r"\]\[model-([^\]]+)\]", text))
            self.assertEqual(used, definitions.keys(), filename)
            self.assertEqual(definitions, {k: SOURCES[k] for k in used}, filename)
            if filename != "REPRODUCE.md":
                self.assertEqual(used, SOURCES.keys(), filename)

    def test_charts_and_replays(self):
        folder = ROOT / "results"
        data = load(folder / "summary.json")
        homepage = (ROOT / "README.md").read_text("utf-8")
        for kind in ("local", "guest", "tasks"):
            table = "\n".join(chart_table(data, kind))
            self.assertIn(table, homepage)
            graphic = ElementTree.parse(folder / f"{kind}.svg")
            targets = [a.attrib["href"] for a in graphic.iterfind(".//{*}a")]
            keys = re.findall(r"\]\[model-([^\]]+)\]", table)
            self.assertEqual(targets, [SOURCES[k] for k in keys])
            self.assertNotIn("![", table)
        self.assertEqual(score_bar(100), "█" * 12)
        self.assertEqual(score_bar(0), "░" * 12)
        self.assertEqual(len(score_bar(82.39)), 12)
        for path in [folder / "index.html", *sorted((ROOT / "examples").glob("*.html"))]:
            text = path.read_text("utf-8")
            for url in SOURCES.values():
                self.assertIn(url, text, path.name)
            self.assertNotIn("/*MODEL_LINKS*/", text)


if __name__ == "__main__":
    unittest.main()
