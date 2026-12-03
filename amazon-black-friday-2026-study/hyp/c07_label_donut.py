"""C7: what the crossed-out price was labelled, in the hand check of flagged product pages.
Counts from the label check (BRIEF.md / results/label_check.json): 80 pages opened, 37 showed a label:
UK 12 RRP + 1 Was, Spain 11 RRP + 2 "Precio mediano", US 7 List Price + 2 Typical price, Italy 2 RRP."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *
style()
LIST, OWN, OPENED = 12 + 11 + 7 + 2, 1 + 2 + 2, 80
n = LIST + OWN
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.pie([LIST, OWN], colors=[C["orange"], C["grey"]], startangle=90, counterclock=False,
       wedgeprops=dict(width=0.36, edgecolor="white", linewidth=2), center=(-0.55, 0))
ax.text(-0.55, 0.1, f"{int(100 * LIST / n + 0.5)} %", ha="center", va="center", fontsize=30, fontweight="bold")
ax.text(-0.55, -0.2, "manufacturer list price", ha="center", va="center", fontsize=11, color=C["text2"])
for i, (v, lab, sub, c) in enumerate([(LIST, "list price", '"RRP", "List Price", "Precio recomendado"', C["orange"]),
                                      (OWN, "Amazon's own recent price", '"Was", "Typical price", "Precio mediano"', C["grey"])]):
    y = 0.35 - i * 0.62
    ax.add_patch(matplotlib.patches.Rectangle((0.75, y - 0.08), 0.16, 0.16, color=c))
    ax.text(1.0, y, f"{int(100 * v / n + 0.5)} %", va="center", fontsize=15, fontweight="bold")
    ax.text(1.42, y + 0.04, lab, va="bottom", fontsize=12)
    ax.text(1.42, y - 0.02, f"{v} pages: {sub}", va="top", fontsize=9, color=C["text2"])
ax.set_xlim(-1.65, 3.2); ax.set_ylim(-1.1, 1.1); ax.set_aspect("equal"); ax.axis("off")
fig.suptitle("What the crossed-out price really was", fontweight="bold", x=0.01, ha="left")
ax.set_title(f"Product pages whose crossed-out price was above every price of the previous two weeks: {n} of the {OPENED} we opened showed a label",
             loc="left", fontsize=9, color=C["text2"], fontweight="normal")
save(fig, "c07_label_donut", "Pages opened by hand in the UK, Spain, the US and Italy.")
