# -*- coding: utf-8 -*-
"""数据清洗与变量构建。"""

from pathlib import Path

import numpy as np
import pandas as pd

from . import config


def winsorize(s: pd.Series, lo: float = 0.01, hi: float = 0.99) -> pd.Series:
    """缩尾处理。"""
    q_lo, q_hi = s.quantile(lo), s.quantile(hi)
    return s.clip(q_lo, q_hi)


def compute_sa(df: pd.DataFrame) -> pd.DataFrame:
    """计算 Size、Age、SA 指数与融资约束指标 SA_abs。"""
    df = df.copy()
    df["size"] = np.log(df["total_assets"].astype(float).clip(lower=1e-6))
    df["age"] = df["year"].astype(int) - df["listing_year"].astype(float)
    df["age"] = df["age"].clip(lower=1)
    df["sa"] = (
        config.SA_SIZE * df["size"]
        + config.SA_SIZE2 * df["size"] ** 2
        + config.SA_AGE * df["age"]
    )
    df["sa_abs"] = df["sa"].abs()  # 绝对值越大，融资约束越强
    return df


def load_firms(full: bool) -> pd.DataFrame:
    if full:
        path = config.DATA_RAW / "firms_raw.csv"
        if not path.exists():
            raise SystemExit(f"[prepare] 未找到 {path}，请先运行 --full 抓取数据。")
        df = pd.read_csv(path)
    else:
        path = config.DATA_SAMPLE / "sample_panel.csv"
        df = pd.read_csv(path)
    return df


def load_dfi() -> pd.DataFrame:
    path = config.DATA_EXTERNAL / "city_dfi.csv"
    if not path.exists():
        raise SystemExit(
            "[prepare] 未找到 data/external/city_dfi.csv，请先下载北大数字普惠金融指数并整理为该文件。"
        )
    dfi = pd.read_csv(path)
    dfi.columns = [c.strip() for c in dfi.columns]
    return dfi


def merge_dfi(df: pd.DataFrame, dfi: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["city"] = df["city"].astype(str).str.strip()
    dfi["city"] = dfi["city"].astype(str).str.strip()
    dfi = dfi[["city", "year", "dfi"]].drop_duplicates(subset=["city", "year"])
    df = df.merge(dfi, on=["city", "year"], how="left")
    return df


def build_panel(full: bool = False) -> pd.DataFrame:
    """构建最终面板：合并、缩尾、生成滞后变量。"""
    df = load_firms(full)
    df = df.dropna(subset=["total_assets", "year"]).copy()

    if not full:
        # 示例数据已含 dfi；真实数据需要外部指数文件
        dfi = None
    else:
        dfi = load_dfi()
        df = merge_dfi(df, dfi)

    df = compute_sa(df)

    for c in config.CONTROLS:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
            df[c] = winsorize(df[c])

    # 企业内滞后一期 DFI
    df = df.sort_values(["code", "year"])
    df["dfi_lag"] = df.groupby("code")["dfi"].shift(1)

    df = df.dropna(subset=["sa_abs", "dfi_lag"])
    return df


def save_panel(df: pd.DataFrame):
    out = config.DATA_INTERIM / "panel.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"[prepare] 面板数据保存 -> {out}，共 {len(df)} 行，{df['code'].nunique()} 家企业")
    return out


if __name__ == "__main__":  # pragma: no cover
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="使用示例数据")
    args = parser.parse_args()
    panel = build_panel(full=not args.demo)
    save_panel(panel)
