import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import sys, re
import pandas as pd
RES = sys.argv[1] if len(sys.argv) > 1 else "results"
OUT = sys.argv[2] if len(sys.argv) > 2 else "paper_figures"
T = f"{RES}/tables"
KEY = {"mitdb": "MIT-BIH", "incartdb": "INCART", "svdb": "SVDB"}
os.makedirs(OUT, exist_ok=True)
DBS = ["MIT-BIH", "INCART", "SVDB"]
COL = {"MIT-BIH": "#0072B2", "INCART": "#D55E00", "SVDB": "#009E73"}
MRK = {"MIT-BIH": "o", "INCART": "s", "SVDB": "^"}
INK, MUTED, GRID = "#1a1a1a", "#555555", "#dddddd"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "lines.linewidth": 1.4})


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.pdf", bbox_inches="tight")
    fig.savefig(f"{OUT}/{name}.png", bbox_inches="tight", dpi=300)
    plt.close(fig)


def fig_design():
    fig, ax = plt.subplots(figsize=(7.2, 2.35))
    ax.set_xlim(0, 100)
    ax.set_ylim(8, 40)
    ax.axis("off")
    boxes = [
        (1, "1  Data", "MIT-BIH (44 records)\nINCART (75 records,\n32 patients)\nSVDB (78 records)\n\nOne lead, 360 Hz,\n256-sample beats,\nAAMI N, S, V, F,\nsix RR features"),
        (21, "2  Protocols", "Split: beat-wise (A1)\nor patient-wise (A2)\n\nSMOTE: none (B1),\nafter split (B2),\nbefore split (B3),\nmatched (B3m)\n\nCells C1 to C6,\nC3m and C6m"),
        (41, "3  Models", "M1 Tiny Transformer\nM2 1-D CNN\nM3 CNN-Transformer\nM1R to M3R (+RR)\n\nStrong references:\ntuned deep model,\nLDA, random forest"),
        (61, "4  Tests", "Paired split gap on\nthe same test records\n\n1-NN lookup with\nshrinking\nreference set\n\nCross-database\ntransfer"),
        (81, "5  Statistics", "Record and seed\npaired bootstrap\n(5,000 resamples)\n\nHolm correction\nover six primary\ncomparisons\nper database"),
    ]
    for x, title, body in boxes:
        ax.add_patch(FancyBboxPatch((x, 9.5), 17.5, 28, boxstyle="round,pad=0.4,rounding_size=1.2", fc="#f4f6f8", ec="#9aa5b1", lw=0.8))
        ax.text(x + 8.75, 35, title, ha="center", va="center", fontsize=8.5, fontweight="bold", color=INK)
        ax.text(x + 8.75, 31.5, body, ha="center", va="top", fontsize=6.8, color=INK, linespacing=1.35)
        if x < 81:
            ax.annotate("", xy=(x + 20.4, 23.5), xytext=(x + 18.6, 23.5), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1))
    save(fig, "fig1_design")


LABELS = [
    ("Split, SMOTE after (C2-C5)", "Split, SMOTE after (C2 vs C5)"),
    ("Split, no SMOTE (C1-C4)", "Split, no SMOTE (C1 vs C4)"),
    ("Timing, beat-wise (C3m-C2)", "Timing only, beat-wise (C3m vs C2)"),
    ("Timing, patient-wise (C6m-C5)", "Timing only, patient-wise (C6m vs C5)"),
    ("Practiced, beat-wise (C3-C2)", "As practised, beat-wise (C3 vs C2)"),
    ("Practiced, patient-wise (C6-C5)", "As practised, patient-wise (C6 vs C5)"),
    ("Reported, beat-wise (C3-C2)", "As reported, beat-wise (C3 vs C2)"),
    ("Reported, patient-wise (C6-C5)", "As reported, patient-wise (C6 vs C5)"),
]


def ci_parse(s):
    m = re.match(r"\s*([+-]?[0-9.]+)\s*\[\s*([+-]?[0-9.]+),\s*([+-]?[0-9.]+)\]", str(s))
    return float(m.group(1)), float(m.group(2)), float(m.group(3))


def load_effects():
    df = pd.read_csv(f"{T}/T03_effects.csv")
    df = df[df.Metric == "mf1"]
    out = []
    for key, label in LABELS:
        vals = []
        for db in KEY:
            row = df[(df.Database == db) & (df.Comparison == key)]
            vals.append(ci_parse(row["Delta [95% CI]"].iloc[0]) if len(row) else (float("nan"),) * 3)
        out.append((label, vals))
    return out


def load_nn():
    df = pd.read_csv(f"{T}/T08_nn_lookup.csv")
    cols = ["all (all test beats)", "no_adjacent (all test beats)", "no_60s (all test beats)", "no_same_patient (all test beats)"]
    return {KEY[r.Database]: ([r[c] for c in cols], r["Patient-wise lookup"]) for _, r in df.iterrows()}


def load_refs():
    df = pd.read_csv(f"{T}/T14_strong_references.csv")
    name = lambda s: "Tuned" if s.startswith("Tuned") else ("LDA" if s.startswith("LDA") else ("RF" if s.startswith("Random") else s))
    refs, bw = {}, {}
    for _, r in df.iterrows():
        db, k = KEY[r.Database], name(r.Reference)
        h = ci_parse(r["Patient-wise macro-F1 [95% CI]"])[0]
        g = ci_parse(r["Split gap [95% CI]"])[0]
        refs.setdefault(db, []).append((k, h, g))
        bw.setdefault(db, {})[k] = r["Beat-wise (same records)"]
    return refs, bw


def load_cross():
    df = pd.read_csv(f"{T}/T09_cross_database.csv")
    out = {}
    for (s, t), g in df.groupby(["Source", "Target"], sort=False):
        g = g.set_index("Cell")
        out[(KEY[s], KEY[t])] = (float(str(g.loc["C2", "Internal (source test records)"]).split()[0]),
                                 float(str(g.loc["C2", "External macro-F1"]).split()[0]),
                                 float(str(g.loc["C5", "Internal (source test records)"]).split()[0]),
                                 float(str(g.loc["C5", "External macro-F1"]).split()[0]))
    return out


EFFECTS = load_effects()
NN = load_nn()
REFS, BW = load_refs()
CROSS = load_cross()


def fig_effects():
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    n = len(EFFECTS)
    offs = [-0.22, 0, 0.22]
    for i, (label, vals) in enumerate(EFFECTS):
        y = n - 1 - i
        if i % 2 == 0:
            ax.axhspan(y - 0.5, y + 0.5, color="#f6f6f6", zorder=0, lw=0)
        for (est, lo, hi), db, o in zip(vals, DBS, offs):
            ax.plot([lo, hi], [y + o, y + o], color=COL[db], lw=1.4, zorder=2)
            ax.plot(est, y + o, MRK[db], color=COL[db], ms=4.5, mec="white", mew=0.6, zorder=3, label=db if i == 0 else None)
    ax.axvline(0, color=MUTED, lw=0.7)
    ax.set_yticks(range(n))
    ax.set_yticklabels([e[0] for e in EFFECTS][::-1])
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlabel("Paired difference in macro-F1 (points), 95% record-and-seed bootstrap interval")
    ax.grid(axis="x", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", ncol=3, fontsize=7)
    save(fig, "fig2_effects")




def fig_nn():
    fig, ax = plt.subplots(figsize=(3.5, 2.7))
    xs = np.arange(4)
    for db in DBS:
        if db not in NN:
            continue
        v, a2 = NN[db]
        ax.plot(xs, v, "-", marker=MRK[db], color=COL[db], ms=4.5, mec="white", mew=0.6, label=db)
        ax.plot([2.75, 3.25], [a2, a2], "--", color=COL[db], lw=1)
    ax.text(2.62, 33.5, "dashed: patient-wise\nlookup level", fontsize=6.3, color=MUTED, ha="right", va="center")
    ax.set_xticks(xs)
    ax.set_xticklabels(["All\nbeats", "No\nadjacent", "No beats\nwithin 60 s", "No same\npatient"])
    ax.set_ylabel("1-NN macro-F1")
    ax.set_ylim(25, 100)
    ax.grid(axis="y", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(loc="lower left", fontsize=7)
    save(fig, "fig5_nn_lookup")




def fig_refs():
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6), sharey=True)
    order = ["Default M2", "Default M2R", "Tuned", "RF", "LDA"]
    for ax, db in zip(axes, DBS):
        d = {k: (h, g) for k, h, g in REFS.get(db, [])}
        if not d:
            continue
        y = np.arange(len(order))[::-1]
        for yy, k in zip(y, order):
            if k not in d:
                continue
            h, g = d[k]
            ax.plot([h, h + g], [yy, yy], color=COL[db], lw=3.2, solid_capstyle="butt", alpha=0.9)
            ax.plot(h, yy, "|", color=INK, ms=7, mew=1.2)
            ax.text(h + g + 1.2, yy, f"+{g:.1f}", va="center", fontsize=6.8, color=INK)
        ax.set_yticks(y)
        ax.set_yticklabels(["Default M2", "Default M2R", "Tuned deep", "Random forest", "LDA"])
        ax.set_xlim(30, 105)
        ax.set_title(db, fontsize=8.5, color=INK)
        ax.grid(axis="x", color=GRID, lw=0.5)
        ax.set_axisbelow(True)
    axes[1].set_xlabel("Macro-F1 on the patient-wise test records: honest score (tick) to beat-wise score (bar end)")
    save(fig, "fig4_strong_references")




def fig_cross():
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    keys = list(CROSS)
    w = 0.19
    for i, k in enumerate(keys):
        bi, be, pi, pe = CROSS[k]
        ax.bar(i - 1.5 * w, bi, w * 0.92, color="#c9d6e3", ec="#0072B2", lw=0.8, label="Beat-wise model, internal" if i == 0 else None)
        ax.bar(i - 0.5 * w, be, w * 0.92, color="#0072B2", label="Beat-wise model, external" if i == 0 else None)
        ax.bar(i + 0.5 * w, pi, w * 0.92, color="#f2d4c2", ec="#D55E00", lw=0.8, label="Patient-wise model, internal" if i == 0 else None)
        ax.bar(i + 1.5 * w, pe, w * 0.92, color="#D55E00", label="Patient-wise model, external" if i == 0 else None)
    ax.set_xticks(range(len(keys)))
    ax.set_xticklabels([f"{s}\nto {t}" for s, t in keys])
    ax.set_ylabel("Macro-F1")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(ncol=4, fontsize=6.8, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    save(fig, "fig7_cross_database")



def load_perclass():
    df = pd.read_csv(f"{T}/T06_per_class.csv")
    out = {}
    for _, r in df.iterrows():
        out.setdefault(KEY[r.Database], []).append((float(r["F1 C2"]), float(r["F1 C5"]), float(str(r.Share).rstrip("%"))))
    return out


def fig_smote():
    eff = {lab: vals for lab, vals in EFFECTS}
    rep = {"Beat-wise": [v[0] for v in eff["As reported, beat-wise (C3 vs C2)"]], "Patient-wise": [v[0] for v in eff["As reported, patient-wise (C6 vs C5)"]]}
    pra = {"Beat-wise": [v[0] for v in eff["As practised, beat-wise (C3 vs C2)"]], "Patient-wise": [v[0] for v in eff["As practised, patient-wise (C6 vs C5)"]]}
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharey=True)
    for ax, split in zip(axes, ["Beat-wise", "Patient-wise"]):
        x = np.arange(3)
        p = np.array(pra[split]); r = np.array(rep[split])
        ax.bar(x, p, width=0.55, color="#0072B2", edgecolor="white", lw=1, label="Gain on real test beats (as practised)")
        ax.bar(x, r - p, width=0.55, bottom=p, color="#a6cbe3", edgecolor="white", lw=1, hatch="///", label="Gain from the changed test set")
        for i in range(3):
            ax.text(x[i], r[i] + 0.7, f"{r[i]:.1f}", ha="center", va="bottom", fontsize=7, color=INK)
            ax.text(x[i] + 0.31, p[i] / 2 if p[i] > 1.5 else p[i] + 0.4, f"{p[i]:.1f}", ha="left", va="center", fontsize=6.5, color=MUTED)
        ax.set_xticks(x); ax.set_xticklabels(DBS)
        ax.set_title(f"{split} split", fontsize=8.5, color=INK)
        ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
        ax.set_ylim(0, max(31, float(np.nanmax(r)) + 4)); ax.set_xlim(-0.5, 2.85)
    axes[0].set_ylabel("Reported gain from pre-split SMOTE\n(macro-F1 points)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, fontsize=7, bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, "fig3_smote_decomposition")


def fig_perclass():
    d = load_perclass()
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6), sharey=True)
    for ax, db in zip(axes, DBS):
        for i, (bw, pw, sh) in enumerate(d[db]):
            ax.plot([i, i], [pw, bw], color="#9aa5b1", lw=1.6, zorder=1)
            ax.plot(i, bw, "o", color=INK, ms=5, zorder=2, label="Beat-wise (C2)" if i == 0 else None)
            ax.plot(i, pw, "o", mfc="white", mec=INK, mew=1.1, ms=5, zorder=2, label="Patient-wise (C5)" if i == 0 else None)
            ax.text(i, 104, f"{sh:.0f}%", ha="center", va="bottom", fontsize=6.8, color=MUTED)
        ax.set_xticks(range(4)); ax.set_xticklabels(["N", "S", "V", "F"])
        ax.set_xlim(-0.6, 3.6); ax.set_ylim(-4, 112)
        ax.set_title(db, fontsize=8.5, color=INK, pad=12)
        ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
    axes[0].set_ylabel("Per-class F1 on the same test patients")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, fontsize=7, bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, "fig6_per_class")


for f in (fig_design, fig_effects, fig_smote, fig_refs, fig_nn, fig_perclass, fig_cross):
    f()
print("Figures written to", OUT)
