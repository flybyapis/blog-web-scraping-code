"""C6: one donut per store: what happened to each product's price on Black Friday vs its own baseline."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *
style(); con = connect()
OUT = os.path.join(CHARTS, "by_country"); os.makedirs(OUT, exist_ok=True)
df = con.execute("""SELECT m, count(*) n,
  avg((r>=1.02)::INT) up, avg((r>0.95 AND r<1.02)::INT) same, avg((r<=0.95 AND r>0.90)::INT) c5,
  avg((r<=0.90 AND r>0.80)::INT) c10, avg((r<=0.80)::INT) c20
FROM rel WHERE d = DATE '2026-11-27' GROUP BY 1""").df().set_index("m")
SL = [("up", "cost more", C["red"]), ("same", "no real change", C["grey"]), ("c5", "cut 5 to 10 %", SEQ[1]),
      ("c10", "cut 10 to 20 %", SEQ[3]), ("c20", "cut 20 % or more", SEQ[5])]
def pct(v): return int(v * 100 + 0.5)   # half-up, as on the study page
for m in MKTS:
    r = df.loc[m]; vals = [r[k] for k, _, _ in SL]
    print(MKT_LABEL[m], int(r.n), [pct(v) for v in vals], "on sale", pct(r.c5 + r.c10 + r.c20), "no deal", pct(r.up + r.same))
    fig, ax = plt.subplots(figsize=(10, 5.6))
    w, _ = ax.pie(vals, colors=[c for _, _, c in SL], startangle=90, counterclock=False,
                  wedgeprops=dict(width=0.36, edgecolor="white", linewidth=2), radius=1.0, center=(-0.55, 0))
    ax.text(-0.55, 0.1, f"{pct(r.up + r.same)} %", ha="center", va="center", fontsize=30, fontweight="bold", color=C["text"])
    ax.text(-0.55, -0.2, "got no real deal", ha="center", va="center", fontsize=11, color=C["text2"])
    for i, (k, lab, c) in enumerate(SL):
        y = 0.62 - i * 0.31
        ax.add_patch(matplotlib.patches.Rectangle((0.75, y - 0.08), 0.16, 0.16, color=c))
        ax.text(1.0, y, f"{pct(r[k])} %", va="center", fontsize=15, fontweight="bold", color=C["text"])
        ax.text(1.42, y, lab, va="center", fontsize=12, color=C["text"])
    ax.set_xlim(-1.65, 2.6); ax.set_ylim(-1.1, 1.1); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle(f"{MKT_LABEL[m]}: what happened to the price on Black Friday", fontweight="bold", x=0.01, ha="left")
    ax.set_title(f"{int(r.n):,} products we tracked on amazon.{m}, Black Friday price vs the product's own usual price", loc="left", fontsize=9.5, color=C["text2"], fontweight="normal")
    base = "Nov 13 to 26" if m == "co.jp" else ("Nov 5 to 16" if m == "com.au" else "Nov 5 to 18")
    fig.tight_layout()
    fig.text(0.01, 0.005, f"Usual price = the product's median price {base}. Cost more = at least 2 % above it. No real change = within 5 % below to 2 % above.",
             fontsize=7.5, color=C["text2"], ha="left", va="bottom")
    p = os.path.join(OUT, f"outcome_{m.replace('.', '_')}.png"); fig.savefig(p, bbox_inches="tight", dpi=150); plt.close(fig)
print("done")
