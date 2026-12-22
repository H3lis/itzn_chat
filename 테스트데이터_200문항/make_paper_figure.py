"""논문 결과 그림(Table 1 수치의 막대그래프)을 300DPI 흑백 인쇄용 PNG로 만든다.

수치 출처: 실험결과_2026-12-15.md, 초기_RAG_Page_Hit_재실험.md (공통 PDF 99문항).
실행: python make_paper_figure.py <출력 PNG 경로>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

plt.rcParams.update({
    "font.family": "Malgun Gothic",
    "font.size": 8,
    "axes.unicode_minus": False,
    "hatch.linewidth": 0.6,
})

INK = "#222222"
MUTED = "#666666"
CTRL = dict(facecolor="#E6E6E6", edgecolor="#404040", hatch="////", linewidth=0.6)
PROP = dict(facecolor="#3A3A3A", edgecolor="#3A3A3A", linewidth=0.6)
W = 0.36  # 막대 폭
GAP = 0.02  # 대조군·제안 막대 사이 간격


def style(ax, title, ymax, yfmt=None):
    ax.set_title(title, fontsize=9, fontweight="bold", color=INK, pad=6)
    ax.set_ylim(0, ymax)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#999999")
    ax.tick_params(colors=INK, length=2, width=0.6)
    ax.yaxis.grid(True, color="#E0E0E0", linewidth=0.5)
    ax.set_axisbelow(True)
    if yfmt:
        ax.yaxis.set_major_formatter(yfmt)


def pair(ax, xs, ctrl, prop, fmt):
    for x, c, p in zip(xs, ctrl, prop):
        if c is not None:
            ax.bar(x - W / 2 - GAP / 2, c, W, **CTRL)
            ax.text(x - W / 2 - GAP / 2, c, fmt(c), ha="center", va="bottom", fontsize=7, color=INK)
            ax.bar(x + W / 2 + GAP / 2, p, W, **PROP)
            ax.text(x + W / 2 + GAP / 2, p, fmt(p), ha="center", va="bottom", fontsize=7, color=INK)
        else:  # 대조군이 없는 지표는 제안 시스템 막대만 가운데에 둔다
            ax.bar(x, p, W, **PROP)
            ax.text(x, p, fmt(p), ha="center", va="bottom", fontsize=7, color=INK)


def main(out):
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 3.2), gridspec_kw={"width_ratios": [1, 1, 1]})
    xs = [0, 1]

    ax = axes[0]
    pair(ax, xs, [0.697, 0.830], [0.980, 0.960], lambda v: f"{v:.3f}")
    ax.set_xticks(xs, ["Page_Hit@3\n대조: 초기 RAG", "FAQ Hit@1\n대조: Dense 단독"], fontsize=7)
    style(ax, "(a) 검색·매칭 정확도", 1.12)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])

    ax = axes[1]
    pair(ax, xs, [None, None], [2.80, 10.83], lambda v: f"{v:.2f}%")
    ax.set_xticks(xs, ["수치 오독률", "수치 누락률"])
    style(ax, "(b) 표·수치 오류율 (%)", 13)
    ax.set_xlabel("대조군 없음 (표·수치 44문항)", fontsize=7, color=MUTED)

    ax = axes[2]
    pair(ax, xs, [8.53, 21.50], [7.30, 15.89], lambda v: f"{v:.2f}")
    ax.set_xticks(xs, ["P50", "P95"])
    style(ax, "(c) 응답 지연 (초)", 25)
    ax.set_xlabel("대조: 최적화 전 구성", fontsize=7, color=MUTED)

    for ax in axes:
        ax.set_xlim(-0.6, 1.6)

    fig.legend(handles=[Patch(**CTRL, label="대조군"), Patch(**PROP, label="제안 시스템")],
               loc="upper center", ncol=2, frameon=False, fontsize=8,
               bbox_to_anchor=(0.5, 1.0), handlelength=1.6)
    fig.tight_layout(rect=(0, 0, 1, 0.92), w_pad=1.6)
    fig.savefig(out, dpi=300, facecolor="white")


def main_column(out):
    """2단 논문의 한 단 폭(약 8.5cm)용. 대조군 설명은 캡션으로 옮기고 글자를 6pt 이상으로 둔다."""
    global W, GAP
    W, GAP = 0.42, 0.03
    fs_tick, fs_val, fs_title = 6.5, 5.8, 7
    fig, axes = plt.subplots(1, 3, figsize=(3.35, 2.0), gridspec_kw={"width_ratios": [1.2, 0.85, 1.2]})
    xs = [0, 1]

    def label(ax, x, v, s):
        ax.text(x, v, s, ha="center", va="bottom", fontsize=fs_val, color=INK)

    def bars(ax, ctrl, prop, fmt):
        for x, c, p in zip(xs, ctrl, prop):
            if c is None:
                ax.bar(x, p, W, **PROP)
                label(ax, x, p, fmt(p))
                continue
            xc, xp = x - W / 2 - GAP / 2, x + W / 2 + GAP / 2
            ax.bar(xc, c, W, **CTRL)
            ax.bar(xp, p, W, **PROP)
            label(ax, xc, c, fmt(c))
            label(ax, xp, p, fmt(p))

    specs = [
        ("(a) 정확도", [0.697, 0.830], [0.980, 0.960], lambda v: f"{v:.3f}",
         ["Page\nHit@3", "FAQ\nHit@1"], 1.12, [0, 0.5, 1.0]),
        ("(b) 오류율(%)", [None, None], [2.80, 10.83], lambda v: f"{v:.2f}",
         ["오독률", "누락률"], 13, [0, 5, 10]),
        ("(c) 지연(초)", [8.53, 21.50], [7.30, 15.89], lambda v: f"{v:.2f}",
         ["P50", "P95"], 25, [0, 10, 20]),
    ]
    for ax, (title, c, p, fmt, ticks, ymax, yt) in zip(axes, specs):
        bars(ax, c, p, fmt)
        ax.set_xticks(xs, ticks, fontsize=fs_tick)
        ax.set_title(title, fontsize=fs_title, fontweight="bold", color=INK, pad=4)
        ax.set_ylim(0, ymax)
        # 모든 막대에 값을 적었으므로 세로축은 지우고 그 폭을 막대에 준다
        ax.set_yticks([])
        ax.set_xlim(-0.52, 1.52)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#999999")
        ax.tick_params(colors=INK, length=0, labelsize=fs_tick)

    fig.legend(handles=[Patch(**CTRL, label="대조군"), Patch(**PROP, label="제안 시스템")],
               loc="upper center", ncol=2, frameon=False, fontsize=fs_tick,
               bbox_to_anchor=(0.5, 1.0), handlelength=1.4, columnspacing=1.2)
    fig.tight_layout(rect=(0, 0, 1, 0.91), w_pad=0.4)
    fig.savefig(out, dpi=300, facecolor="white")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--column":
        main_column(sys.argv[1])
    else:
        main(sys.argv[1])
