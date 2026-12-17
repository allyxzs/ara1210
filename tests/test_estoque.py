import json, re, sys, threading, unittest, urllib.request
from http.server import HTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from estoque_gestor.core import analyze, chart_svg, demo, DEMO_ITEMS
from estoque_gestor.server import Handler
from estoque_gestor.web import PAGE

ROOT = Path(__file__).resolve().parent.parent

class TestCore(unittest.TestCase):
    def test_demo_shape(self):
        d = demo()
        self.assertEqual(d["skuCount"], 8)
        self.assertGreater(d["stockValue"], 0)
        self.assertEqual(len(d["rows"]), 8)
    def test_reorder_math(self):
        s = analyze([{"sku": "X", "name": "X item", "onHand": 100, "demandPerDay": 10,
                      "demandStdPerDay": 0, "leadTimeDays": 5, "unitCost": 10, "orderCost": 50}])
        x = s["items"][0]
        self.assertEqual(x["daysCover"], 10)
        self.assertEqual(x["reorderPoint"], 50)
        self.assertEqual(x["status"], "ok")
        self.assertGreater(x["eoq"], 0)
    def test_critical_and_excess(self):
        s = analyze([
            {"sku": "A", "name": "A", "onHand": 5, "demandPerDay": 10, "demandStdPerDay": 4,
             "leadTimeDays": 9, "unitCost": 1},
            {"sku": "B", "name": "B", "onHand": 5000, "demandPerDay": 10, "demandStdPerDay": 1,
             "leadTimeDays": 2, "unitCost": 1}])
        self.assertEqual(s["items"][0]["status"], "critical")
        self.assertEqual(s["items"][1]["status"], "excess")
        self.assertGreater(s["items"][0]["suggestedOrder"], 0)
    def test_abc_classes(self):
        d = demo()
        self.assertTrue(all(x["abc"] in "ABC" for x in d["items"]))
        self.assertGreaterEqual(d["classA"], 1)
    def test_validation(self):
        with self.assertRaises(ValueError):
            analyze([])
        with self.assertRaises(ValueError):
            analyze([{"sku": "X", "name": "X", "onHand": 1, "demandPerDay": 0,
                      "leadTimeDays": 1, "unitCost": 1}])
    def test_chart_deterministic(self):
        self.assertEqual(chart_svg(), chart_svg())
        self.assertIn("Coffee 500g", chart_svg())

class TestI18n(unittest.TestCase):
    def test_dictionaries_same_keys(self):
        m = re.search(r"const I18N=(\{.*?\});\n", PAGE, re.S)
        self.assertIsNotNone(m)
        d = json.loads(m.group(1))
        self.assertEqual(sorted(d), ["en", "es", "pt"])
        keys = sorted(d["en"])
        self.assertEqual(sorted(d["pt"]), keys)
        self.assertEqual(sorted(d["es"]), keys)
        self.assertGreaterEqual(len(keys), 20)
        for lang in d:
            for k in keys:
                self.assertTrue(d[lang][k], f"{lang}.{k} empty")
    def test_selector_and_preference(self):
        for frag in ('data-lang="en"', 'data-lang="pt"', 'data-lang="es"',
                     'localStorage.getItem("ara1210-lang")',
                     'localStorage.setItem("ara1210-lang"', '||"en"',
                     "document.documentElement.lang"):
            self.assertIn(frag, PAGE)
    def test_readmes_link_each_other(self):
        for name in ("README.md", "README.pt-BR.md", "README.es.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for other in ("README.md", "README.pt-BR.md", "README.es.md",
                          "assets/demo.gif", "assets/print.png", "assets/grafico.svg"):
                self.assertIn(other, text)

class TestServer(unittest.TestCase):
    def test_health_demo_manage_page(self):
        srv = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            health = json.load(urllib.request.urlopen(base + "/api/health"))
            self.assertEqual(health, {"ok": True, "agente": "ara1210", "porta": 12100})
            self.assertEqual(json.load(urllib.request.urlopen(base + "/api/demo"))["skuCount"], 8)
            req = urllib.request.Request(base + "/api/manage",
                data=json.dumps({"items": DEMO_ITEMS[:2]}).encode(),
                headers={"Content-Type": "application/json"})
            self.assertEqual(json.load(urllib.request.urlopen(req))["skuCount"], 2)
            page = urllib.request.urlopen(base + "/").read().decode()
            self.assertIn("Inventory Manager", page)
        finally:
            srv.shutdown()

if __name__ == "__main__":
    unittest.main()
