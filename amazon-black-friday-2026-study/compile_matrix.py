"""Compile results/verdicts.jsonl into results/matrix.md (hypothesis x country) and results/notes.md (one line per cell)."""
import json, os, collections
from common import MKTS, MKT_LABEL, RESULTS, HERE
recs = [json.loads(l) for l in open(RESULTS)]
by = collections.OrderedDict()
titles = {}
for r in recs:
    by.setdefault(r["h"], {})[r["m"]] = r; titles[r["h"]] = r["title"]
def key(h): return int(h[1:])
hs = sorted(by, key=key)
sym = {"confirmed": "✅", "busted": "❌", "mixed": "➖", "n/a": "·"}
out = ["# Verdict matrix", "", "✅ confirmed · ❌ busted · ➖ mixed · · not applicable", "",
       "| # | Hypothesis | " + " | ".join(MKT_LABEL[m] for m in MKTS) + " | Overall |", "|---|---|" + "---|" * (len(MKTS) + 1)]
notes = ["# Per-cell notes", ""]
for h in hs:
    cells = []; cnt = collections.Counter()
    for m in MKTS:
        r = by[h].get(m)
        v = r["verdict"] if r else "n/a"; cnt[v] += 1
        val = "" if not r or r.get("value") is None or v == "n/a" else f" {r['value']}"
        cells.append(sym.get(v, v) + val)
    applicable = sum(cnt[v] for v in ("confirmed", "busted", "mixed"))
    if applicable == 0: overall = "n/a"
    elif cnt["confirmed"] >= 0.75 * applicable: overall = "CONFIRMED"
    elif cnt["busted"] >= 0.75 * applicable: overall = "BUSTED"
    else: overall = f"MIXED ({cnt['confirmed']}✅ {cnt['busted']}❌ {cnt['mixed']}➖)"
    out.append(f"| {h} | {titles[h]} | " + " | ".join(cells) + f" | {overall} |")
    notes.append(f"## {h} {titles[h]}")
    for m in MKTS:
        r = by[h].get(m)
        if r and r.get("note"): notes.append(f"- **{MKT_LABEL[m]}** ({r['verdict']}): {r['note']}")
    notes.append("")
open(os.path.join(HERE, "results", "matrix.md"), "w").write("\n".join(out) + "\n")
open(os.path.join(HERE, "results", "notes.md"), "w").write("\n".join(notes) + "\n")
print("\n".join(out))

# per-country scorecards
sc = ["# Country scorecards", "", "One section per store: every hypothesis with its verdict and the number behind it.", ""]
for m in MKTS:
    sc.append(f"## {MKT_LABEL[m]} (amazon.{m})")
    for h in hs:
        r = by[h].get(m)
        if not r or r["verdict"] == "n/a": continue
        sc.append(f"- {sym[r['verdict']]} **{h} {titles[h]}** — {r.get('note', '')}")
    sc.append("")
open(os.path.join(HERE, "results", "scorecards.md"), "w").write("\n".join(sc) + "\n")
