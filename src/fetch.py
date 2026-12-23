# -*- coding: utf-8 -*-
"""数据抓取（akshare）。

说明：真实数据抓取需要安装 akshare 并联网。抓取结果写入 data/raw/firms_raw.csv，
再由 prepare.py 合并城市数字普惠金融指数并构建面板。

akshare 接口可能随版本更新而变化，本模块对常见接口做了兼容与容错。
"""

import re
from pathlib import Path

import pandas as pd

from . import config


def _require_akshare():
    try:
        import akshare as ak
        return ak
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "未安装 akshare，请先执行: pip install -r requirements.txt"
        ) from exc


def get_members(ak):
    """获取专精特新概念板块的股票代码。"""
    df = ak.stock_board_concept_cons_em(symbol="专精特新")
    df = df.rename(columns={"代码": "code", "名称": "name"})
    return df[["code", "name"]]


def get_listing_year(ak, code):
    """返回上市年份。"""
    try:
        info = ak.stock_individual_info_em(symbol=code)
        mapping = dict(zip(info["item"], info["value"]))
        for key in ("上市时间", "上市日期"):
            if key in mapping:
                return int(str(mapping[key])[:4])
    except Exception:
        pass
    return None


def get_city(ak, code):
    """从 cninfo 注册地址提取城市（地级市/直辖市）。"""
    try:
        info = ak.stock_profile_cninfo(symbol=code)
        if isinstance(info, pd.DataFrame):
            mapping = dict(zip(info["item"], info["value"]))
        else:
            mapping = dict(info)
        addr = mapping.get("注册地址") or mapping.get("注册地") or ""
    except Exception:
        addr = ""
    # 直辖市
    for dc in ("北京", "上海", "天津", "重庆"):
        if dc in addr:
            return dc
    m = re.search(r"([\u4e00-\u9fa5]{2,5}市)", addr)
    if m:
        city = m.group(1).replace("市", "")
        return city
    m = re.search(r"([\u4e00-\u9fa5]{2,6}州)", addr)
    return m.group(1) if m else None


def get_financials(ak, code):
    """抓取单个公司的财务数据（新浪财务指标 + 东方财富资产负债表）。"""
    try:
        ind = ak.stock_financial_analysis_indicator(
            symbol=code, start_year=str(config.START_YEAR)
        )
        ind = ind.rename(columns={
            "日期": "report_date",
            "净资产收益率": "roe",
            "总资产净利润率": "roa",
            "资产负债率": "leverage",
            "主营业务收入增长率": "revenue_growth",
        })
        keep = ["report_date", "roe", "roa", "leverage", "revenue_growth"]
        ind = ind[[c for c in keep if c in ind.columns]].copy()
    except Exception:
        ind = pd.DataFrame()

    try:
        bs = ak.stock_balance_sheet_by_report_em(symbol=code)
        bs = bs.rename(columns={"报告日期": "report_date", "资产总计": "total_assets"})
        bs = bs[["report_date", "total_assets"]].copy()
    except Exception:
        bs = pd.DataFrame()

    if ind.empty and bs.empty:
        return pd.DataFrame()

    if ind.empty:
        out = bs
    elif bs.empty:
        out = ind
    else:
        out = pd.merge(ind, bs, on="report_date", how="outer")
    out["code"] = code
    return out


def fetch_all(start: int = None, end: int = None):
    """抓取全部专精特新成员的财务与信息，保存到 data/raw/firms_raw.csv。"""
    ak = _require_akshare()
    members = get_members(ak)
    print(f"[fetch] 共 {len(members)} 家专精特新企业")

    rows = []
    for code, name in members.itertuples(index=False):
        fin = get_financials(ak, code)
        if fin.empty:
            continue
        fin["name"] = name
        fin["listing_year"] = get_listing_year(ak, code)
        fin["city"] = get_city(ak, code)
        rows.append(fin)
        if len(rows) % 50 == 0:
            print(f"[fetch] 已处理 {len(rows)} 家")

    if not rows:
        raise SystemExit("[fetch] 未抓取到数据，请检查 akshare 版本与网络。")

    df = pd.concat(rows, ignore_index=True)
    df["report_date"] = pd.to_datetime(df["report_date"], errors="coerce")
    df["year"] = df["report_date"].dt.year
    df = df.dropna(subset=["year"]).copy()

    # 仅保留年报（12-31），简化处理
    df = df[df["report_date"].dt.month == 12].copy()

    if start and end:
        df = df[(df["year"] >= start) & (df["year"] <= end)]

    for c in ("total_assets", "leverage", "roa", "revenue_growth"):
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    out = df[["code", "name", "year", "city", "listing_year",
              "total_assets", "leverage", "roa", "revenue_growth"]].copy()
    out.to_csv(config.DATA_RAW / "firms_raw.csv", index=False, encoding="utf-8-sig")
    print(f"[fetch] 完成，保存 {len(out)} 行 -> {config.DATA_RAW / 'firms_raw.csv'}")
    return out


if __name__ == "__main__":  # pragma: no cover
    fetch_all()
