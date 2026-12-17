"""CLI: demo | manage <file.json> | grafico [out.svg] | serve | --version [--lang en|pt|es]"""
import argparse, json, sys
from .core import analyze, chart_svg, demo, report
from .server import serve

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "version"):
        print("ara1210 1.0.0"); return 0
    ap = argparse.ArgumentParser(prog="ara1210")
    ap.add_argument("cmd", nargs="?", default="demo",
                    choices=["demo", "manage", "gerenciar", "grafico", "serve"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--lang", default="en", choices=["en", "pt", "es"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "demo":
            d = demo()
            print(json.dumps(d, indent=2) if a.json else report(d, a.lang), end="" if not a.json else "\n")
        elif a.cmd in ("manage", "gerenciar"):
            if not a.arg:
                print("usage: ara1210 manage exemplo/estoque.json", file=sys.stderr); return 2
            with open(a.arg, encoding="utf-8") as f:
                summary = analyze(json.load(f)["items"])
            print(json.dumps(summary, indent=2) if a.json else report(summary, a.lang),
                  end="" if not a.json else "\n")
        elif a.cmd == "grafico":
            out = a.arg or "assets/grafico.svg"
            with open(out, "w", encoding="utf-8") as f:
                f.write(chart_svg())
            print("wrote", out)
        elif a.cmd == "serve":
            serve()
    except (ValueError, KeyError, OSError) as e:
        print(f"error: {e}", file=sys.stderr); return 1
    return 0
