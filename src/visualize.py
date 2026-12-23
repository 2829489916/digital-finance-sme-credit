# -*- coding: utf-8 -*-
"""图表输出（matplotlib）。"""

from pathlib import Path

import pandas as pd

from . import config


def _require_mpl():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt
    except ImportError:
        return None


def run():
    path = config.DATA_INTERIM / "panel.csv"
    if not path.exists():
        raise SystemExit(f"[visualize] 未找到 {path}")
    plt = _require_mpl()
    if plt is None:
        print("[visualize] 未安装 matplotlib，跳过图表输出（pip install -r requirements.txt 后可生成）")
        return

    df = pd.read_csv(path)
    # 图1：DFI 与融资约束的散点关系（分箱均值）
    fig, ax = plt.subplots(figsize=(7, 4.4))
    tmp = df.copy()
    tmp["dfi_bin"] = pd.qcut(tmp["dfi_lag"], 10, labels=False, duplicates="drop")
    means = tmp.groupby("dfi_bin")["sa_abs"].mean()
    ax.plot(means.index, means.values, "-o", color="#1F3A5F", lw=2)
    ax.set_xlabel("数字普惠金融指数（十分位）")
    ax.set_ylabel("融资约束 SA_abs 均值")
    ax.set_title("数字普惠金融与融资约束（分箱均值）")
    fig.tight_layout()
    fig.savefig(config.FIGURES / "dfi_vs_sa.png", dpi=150)
    plt.close(fig)

    # 图2：融资约束的年份趋势
    fig, ax = plt.subplots(figsize=(7, 4.4))
    trend = df.groupby("year")["sa_abs"].mean()
    ax.bar(trend.index.astype(str), trend.values, color="#2E7D8F", width=0.6)
    ax.set_xlabel("年份")
    ax.set_ylabel("融资约束 SA_abs 均值")
    ax.set_title("融资约束年份趋势")
    fig.tight_layout()
    fig.savefig(config.FIGURES / "sa_trend.png", dpi=150)
    plt.close(fig)

    print("[visualize] 图表已保存 -> figures/")


if __name__ == "__main__":  # pragma: no cover
    run()
