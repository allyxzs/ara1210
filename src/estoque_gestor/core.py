"""Core: days of cover, safety stock, reorder point, EOQ, ABC class."""
import math

Z95 = 1.65          # 95% service factor
HOLDING_RATE = 0.25 # per year, fraction of unit cost
REVIEW_DAYS = 7

DEMO_ITEMS = [
    {"sku": "CAF-500", "name": "Coffee 500g", "onHand": 420, "demandPerDay": 20, "demandStdPerDay": 6, "leadTimeDays": 7, "unitCost": 18.5, "orderCost": 60},
    {"sku": "ARR-5K", "name": "Rice 5kg", "onHand": 180, "demandPerDay": 20, "demandStdPerDay": 5, "leadTimeDays": 5, "unitCost": 24.0, "orderCost": 60},
    {"sku": "AZE-750", "name": "Olive oil 750ml", "onHand": 320, "demandPerDay": 5, "demandStdPerDay": 2, "leadTimeDays": 14, "unitCost": 42.0, "orderCost": 80},
    {"sku": "MAC-500", "name": "Pasta 500g", "onHand": 560, "demandPerDay": 40, "demandStdPerDay": 10, "leadTimeDays": 6, "unitCost": 6.2, "orderCost": 45},
    {"sku": "FEI-1K", "name": "Beans 1kg", "onHand": 150, "demandPerDay": 30, "demandStdPerDay": 9, "leadTimeDays": 8, "unitCost": 9.8, "orderCost": 45},
    {"sku": "ACU-1K", "name": "Sugar 1kg", "onHand": 760, "demandPerDay": 20, "demandStdPerDay": 4, "leadTimeDays": 4, "unitCost": 5.4, "orderCost": 40},
    {"sku": "FAR-1K", "name": "Flour 1kg", "onHand": 240, "demandPerDay": 20, "demandStdPerDay": 7, "leadTimeDays": 6, "unitCost": 4.9, "orderCost": 40},
    {"sku": "CHA-20", "name": "Tea box 20", "onHand": 450, "demandPerDay": 5, "demandStdPerDay": 1.5, "leadTimeDays": 21, "unitCost": 11.0, "orderCost": 70},
]

def _num(item, key, default=None):
    v = item.get(key, default)
    if v is None or not isinstance(v, (int, float)):
        raise ValueError(f"{item.get('sku','?')}: {key} must be a number")
    return float(v)

def analyze(items):
    if not items:
        raise ValueError("no items: expected {\"items\":[...]}")
    out = []
    for it in items:
        sku, name = str(it.get("sku", "")), str(it.get("name", ""))
        if not sku or not name:
            raise ValueError("each item needs sku and name")
        on_hand = _num(it, "onHand"); demand = _num(it, "demandPerDay")
        std = _num(it, "demandStdPerDay", 0); lead = _num(it, "leadTimeDays")
        unit = _num(it, "unitCost"); order_cost = _num(it, "orderCost", 50)
        if demand <= 0 or lead < 0 or on_hand < 0 or unit < 0:
            raise ValueError(f"{sku}: demand>0, lead/onHand/unitCost>=0 required")
        cover = on_hand / demand
        safety = Z95 * std * math.sqrt(lead)
        reorder = demand * lead + safety
        annual = demand * 365
        eoq = math.sqrt(2 * annual * order_cost / max(unit * HOLDING_RATE, 0.01)) if unit > 0 else 0
        suggested = max(0, math.ceil(reorder + demand * REVIEW_DAYS - on_hand))
        if on_hand <= safety:
            status = "critical"
        elif on_hand <= reorder:
            status = "reorder"
        elif cover > 90:
            status = "excess"
        else:
            status = "ok"
        out.append({"sku": sku, "name": name, "onHand": on_hand, "daysCover": round(cover, 1),
                    "safetyStock": round(safety), "reorderPoint": round(reorder),
                    "eoq": round(eoq), "suggestedOrder": suggested, "status": status,
                    "stockValue": round(on_hand * unit, 2),
                    "annualValue": round(annual * unit, 2)})
    total_annual = sum(x["annualValue"] for x in out) or 1
    cum = 0
    for x in sorted(out, key=lambda z: -z["annualValue"]):
        cum += x["annualValue"] / total_annual
        x["abc"] = "A" if cum <= 0.70 else ("B" if cum <= 0.90 else "C")
    total_value = round(sum(x["stockValue"] for x in out), 2)
    to_reorder = sum(1 for x in out if x["status"] in ("reorder", "critical"))
    class_a = sum(1 for x in out if x["abc"] == "A")
    return {"date": "2026-12-17", "items": out, "skuCount": len(out),
            "stockValue": total_value, "toReorder": to_reorder, "classA": class_a,
            "kpis": [{"k": "k1", "v": str(len(out))},
                     {"k": "k2", "v": f"{total_value:,.0f}"},
                     {"k": "k3", "v": str(to_reorder)}, {"k": "k4", "v": str(class_a)}],
            "rows": [{"name": x["name"], "value": f"{x['daysCover']:.0f} d",
                      "detail": f"{x['sku']} · ABC {x['abc']} · reorder at {x['reorderPoint']} · order {x['suggestedOrder']}",
                      "status": x["status"], "fill": min(100, x["daysCover"])} for x in out]}

def demo():
    return analyze(DEMO_ITEMS)

def report(summary, lang="en"):
    titles = {"en": "ARA 1210 Inventory Manager — demo (fictional SKUs) (2026-12-17)",
              "pt": "ARA 1210 Gestor de Estoque — demo (SKUs fictícios) (2026-12-17)",
              "es": "ARA 1210 Gestor de Inventario — demo (SKU ficticios) (2026-12-17)"}
    lines = [titles.get(lang, titles["en"])]
    for x in summary["items"]:
        lines.append(f"- {x['sku']:<8} {x['name']:<16} cover {x['daysCover']:>5.0f} d  "
                     f"safety {x['safetyStock']:>4}  reorder {x['reorderPoint']:>4}  "
                     f"EOQ {x['eoq']:>5}  order {x['suggestedOrder']:>4}  ABC {x['abc']}  {x['status']}")
    lines.append(f"{summary['skuCount']} SKUs · stock value {summary['stockValue']:,.2f} · "
                 f"{summary['toReorder']} to reorder · {summary['classA']} class A")
    return "\n".join(lines) + "\n"

def chart_svg():
    items = demo()["items"]
    max_cover = max(x["daysCover"] for x in items) or 1
    bars = ""
    for i, x in enumerate(items):
        w = round(500 * x["daysCover"] / max_cover)
        bars += (f'<text x="24" y="{86 + i * 44}" fill="#f4f6fb" font-size="16">{x["name"]}</text>'
                 f'<rect x="190" y="{68 + i * 44}" width="{w}" height="24" rx="8" fill="#34d399"/>'
                 f'<text x="{202 + w}" y="{86 + i * 44}" fill="#a3e635" font-size="15">{x["daysCover"]:.0f} d</text>\n')
    h = 110 + len(items) * 44
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="780" height="{h}" viewBox="0 0 780 {h}">\n'
            f'<rect width="780" height="{h}" fill="#04120c"/>\n'
            f'<text x="24" y="40" fill="#34d399" font-size="22" font-weight="bold">ARA 1210 · days of cover by SKU</text>\n'
            f'{bars}</svg>\n')
