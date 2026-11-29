"""THE graph: each metric vs bit width, thresholds drawn, crossings marked.

    python -m emulator.plot                                  # data/scratch -> figures/scratch
    python -m emulator.plot --sweep data/sweep.csv --depth data/depth.csv --outdir figures
"""
import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .records import read_rows

PANELS = [
    ("chsh", "CHSH win rate", "above"),
    ("grover", "Grover success (4 boxes)", "above"),
    ("tvd", "Interference TVD vs float64", "below"),
]


def series(rows, test):
    pts = sorted(((int(r["bits"]), float(r["value"])) for r in rows
                  if r["test"] == test and r["bits"] != "float64"), reverse=True)
    ref = next((float(r["value"]) for r in rows if r["test"] == test and r["bits"] == "float64"), None)
    thr = next(float(r["threshold"]) for r in rows if r["test"] == test)
    return pts, ref, thr


def first_failure(pts, thr, direction):
    """Walking from wide to narrow, the first bit width that fails, and the last that passed."""
    last_pass = None
    for b, v in pts:
        ok = v > thr if direction == "above" else v <= thr
        if not ok:
            return b, last_pass
        last_pass = b
    return None, last_pass


def plot_sweep(rows, path):
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
    floors = []
    for ax, (test, label, direction) in zip(axes, PANELS):
        pts, ref, thr = series(rows, test)
        bits = [b for b, _ in pts]
        vals = [v for _, v in pts]
        ax.plot(bits, vals, "o-", color="#2a6fdb", label="quantized")
        if ref is not None:
            ax.axhline(ref, color="#888", lw=1, ls=":", label="float64")
        ax.axhline(thr, color="#d1495b", lw=1.5, ls="--", label=f"threshold {thr:g}")
        fail, last_pass = first_failure(pts, thr, direction)
        floors.append(last_pass)
        if fail is not None:
            ax.axvspan(min(bits) - 0.5, fail + 0.5, color="#d1495b", alpha=0.08)
            ax.annotate(f"fails at {fail}", xy=(fail, vals[bits.index(fail)]), xytext=(-70, 12),
                        textcoords="offset points", color="#d1495b", fontsize=9)
        ax.set_title(label)
        ax.set_xlabel("fraction bits")
        ax.set_xlim(max(bits) + 0.5, min(bits) - 0.5)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    known = [f for f in floors if f is not None]
    if known and len(known) == len(floors):
        fig.suptitle(f"Minimum bit width keeping all three tests quantum: {max(known)}")
    plt.savefig(path, dpi=200)
    plt.close(fig)


def plot_depth(rows, path):
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
    widths = sorted({int(r["bits"]) for r in rows if r["bits"] != "float64"}, reverse=True)
    for ax, test, label in [(axes[0], "stress_tvd", "Stress TVD vs depth"),
                            (axes[1], "stress_chsh", "CHSH win rate vs depth")]:
        thr = next(float(r["threshold"]) for r in rows if r["test"] == test)
        cmap = plt.get_cmap("viridis")
        for i, b in enumerate(widths):
            pts = sorted((int(r["depth"]), float(r["value"])) for r in rows if r["test"] == test and r["bits"] == str(b))
            ax.plot([d + 1 for d, _ in pts], [v for _, v in pts], "o-", ms=3,
                    color=cmap(i / max(len(widths) - 1, 1)), label=f"{b} bits")
        ax.axhline(thr, color="#d1495b", lw=1.5, ls="--")
        ax.set_xscale("log", base=2)
        ax.set_xlabel("stress blocks + 1")
        ax.set_title(label)
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=7, ncol=2)
    groves = sorted({r["test"] for r in rows if r["test"].startswith("grover")})
    for test in groves:
        pts = sorted(((int(r["bits"]), float(r["value"])) for r in rows
                      if r["test"] == test and r["bits"] != "float64"), reverse=True)
        thr = next(float(r["threshold"]) for r in rows if r["test"] == test)
        line, = axes[2].plot([b for b, _ in pts], [v for _, v in pts], "o-", label=f"{test[6:]} qubits")
        axes[2].axhline(thr, color=line.get_color(), lw=1, ls="--")
    axes[2].set_xlim(max(widths) + 0.5, min(widths) - 0.5)
    axes[2].set_xlabel("fraction bits")
    axes[2].set_title("Grover success (dashed = classical ceiling)")
    axes[2].grid(alpha=0.3)
    axes[2].legend(fontsize=8)
    plt.savefig(path, dpi=200)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", default="data/scratch/sweep.csv")
    ap.add_argument("--depth", default="data/scratch/depth.csv")
    ap.add_argument("--outdir", default="figures/scratch")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    if os.path.exists(args.sweep):
        plot_sweep(read_rows(args.sweep), os.path.join(args.outdir, "sweep.png"))
        print(f"wrote {args.outdir}/sweep.png")
    if os.path.exists(args.depth):
        plot_depth(read_rows(args.depth), os.path.join(args.outdir, "depth.png"))
        print(f"wrote {args.outdir}/depth.png")


if __name__ == "__main__":
    main()
