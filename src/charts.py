"""Charts for the article. Usage: python src/charts.py (after analyze.py; writes to results/charts/)."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analyze import GAP_LIMIT, RHO_LIMIT, famous_people, prepare

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "charts"
INK, MUTED, GRID, BAND, BLUE, ORANGE = "#191919", "#666666", "#e4e4e4", "#efefef", "#257de0", "#f47230"
plt.rcParams.update({"font.family": ["Liberation Sans", "Noto Sans CJK HK", "DejaVu Sans"], "font.size": 12, "text.color": INK,
                     "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                     "xtick.major.size": 0, "ytick.major.size": 0})

TEXT = {
    "": {
        "main": ("All three results fall in the \"too small to matter\" zone",
                 "Dot: estimate. Line: 95% interval. The grey zone was fixed before the analysis was run."),
        "rows": ("Lifespan", "Fame", "Famous minus obscure"), "zone": "Grey zone: too small to matter",
        "axes": ("Correlation with weight", "Difference in average weight, in qian"),
        "dist": ("Famous and obscure people have almost the same weights",
                 "Share of each group per 3-qian step. Raw shares, not adjusted for birth year or field."),
        "groups": ("Famous ({:,} people)", "Obscure ({:,} people)"), "weight": "Weight in qian (10 qian = 1 liang)",
        "life": ("Average age at death barely changes with weight",
                 "{:,} famous people. Lines: 95% intervals. The axis starts at 65 years. Raw averages, made after the main test."),
        "fifths": "Weight in qian, lightest fifth to heaviest fifth", "range": "{} to {}"},
    "_zh": {
        "main": ("三個結果都落在「小到可以不理」的範圍", "圓點：估計值。橫線：95% 區間。灰色地帶在分析之前已經定好。"),
        "rows": ("壽命", "名氣", "名人減無名氏"), "zone": "灰色地帶：小到可以不理",
        "axes": ("與骨重的相關係數", "平均骨重差距（錢）"),
        "dist": ("名人與無名氏的骨重幾乎一樣", "每3錢一格，各組所佔百分比。未按出生年份或行業調整。"),
        "groups": ("名人（{:,}人）", "無名氏（{:,}人）"), "weight": "骨重（錢，10錢為1兩）",
        "life": ("骨頭輕重，平均壽命相差無幾", "{:,}位名人。直線：95% 區間。縱軸由65歲開始。未經調整的平均數，在主要分析之後繪製。"),
        "fifths": "骨重（錢），由最輕的五分一到最重的五分一", "range": "{}至{}"},
}


def finish(fig, name, title, note):
    fig.text(0.02, 0.965, title, size=16, weight="bold", va="top")
    fig.text(0.02, 0.02, note, size=10, color=MUTED, va="bottom")
    fig.savefig(OUT / name, dpi=200, facecolor="white")
    plt.close(fig)


def main_results(res, lang):
    t = TEXT[lang]
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.2), height_ratios=[2, 1])
    fig.subplots_adjust(left=0.27, right=0.96, top=0.84, bottom=0.2, hspace=0.75)
    panels = [([(t["rows"][0], res["H1"]), (t["rows"][1], res["H2"])], "rho", RHO_LIMIT, 0.16, t["axes"][0]),
              ([(t["rows"][2], res["H3"])], "gap", GAP_LIMIT, 1.6, t["axes"][1])]
    for ax, (rows, key, limit, span, label) in zip(axes, panels):
        ax.axvspan(-limit, limit, color=BAND, lw=0)
        ax.axvline(0, color=MUTED, lw=1)
        for y, (name, r) in enumerate(rows):
            ax.plot(r["ci95"], [y, y], color=BLUE, lw=2, solid_capstyle="round")
            ax.plot(r[key], y, "o", color=BLUE, ms=9, mec="white", mew=2)
            ax.annotate(f"{r[key]:+.2f}", (r[key], y), (0, 9), textcoords="offset points", ha="center", size=11)
        ax.set(xlim=(-span, span), ylim=(len(rows) - 0.4, -0.7), yticks=range(len(rows)), xlabel=label)
        ax.set_yticklabels([n for n, _ in rows], color=INK)
        ax.spines["bottom"].set_visible(False)
    axes[0].text(0, 1.04, t["zone"], transform=axes[0].get_xaxis_transform(),
                 ha="center", color=MUTED, size=10.5)
    finish(fig, f"main_results{lang}.png", *t["main"])


def distributions(df, lang):
    t = TEXT[lang]
    bins = np.arange(20, 75, 3)
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.subplots_adjust(left=0.08, right=0.96, top=0.84, bottom=0.2)
    for group, color, label in (("yes", BLUE, t["groups"][0]), ("no", ORANGE, t["groups"][1])):
        w = df.loc[df["famous"] == group, "weight"]
        share = np.histogram(w, bins)[0] / len(w) * 100
        ax.plot(bins[:-1] + 1, share, color=color, lw=2, label=label.format(len(w)))
    ax.set(xlabel=t["weight"], ylim=(0, None), xlim=(20, 72))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", labelcolor=INK, facecolor="white", framealpha=1, edgecolor="white")
    finish(fig, f"distributions{lang}.png", *t["dist"])


def lifespan(df, lang):
    t = TEXT[lang]
    d = famous_people(df)
    fifth = pd.qcut(d["weight"], 5)
    g = d.groupby(fifth, observed=True)["age_at_death"].agg(["mean", "sem", "size"])
    rng = d.groupby(fifth, observed=True)["weight"].agg(["min", "max"])
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.subplots_adjust(left=0.08, right=0.96, top=0.84, bottom=0.22)
    x = np.arange(len(g))
    ax.vlines(x, g["mean"] - 1.96 * g["sem"], g["mean"] + 1.96 * g["sem"], color=BLUE, lw=2)
    ax.plot(x, g["mean"], "o", color=BLUE, ms=9, mec="white", mew=2)
    for i, m in enumerate(g["mean"]):
        ax.annotate(f"{m:.1f}", (i, m), (10, 0), textcoords="offset points", va="center")
    ax.set(xlim=(-0.5, len(g) - 0.4), ylim=(65, 85), xlabel=t["fifths"])
    ax.set_xticks(x, [t["range"].format(a, b) for a, b in rng.to_numpy()])
    ax.yaxis.set_major_locator(plt.MultipleLocator(5))
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    finish(fig, f"lifespan{lang}.png", t["life"][0], t["life"][1].format(len(d)))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    results = json.loads((ROOT / "results" / "main.json").read_text(encoding="utf-8"))["main"]
    people = prepare(pd.read_csv(ROOT / "data/raw/births.csv"), pd.read_csv(ROOT / "data/raw/outcomes.csv"))
    for lang in TEXT:
        main_results(results, lang)
        distributions(people, lang)
        lifespan(people, lang)
