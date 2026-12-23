# -*- coding: utf-8 -*-
"""生成演示用示例面板数据（合成数据，仅用于跑通流程）。"""

from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

cities = ["长沙", "株洲", "湘潭", "衡阳", "岳阳", "常德", "邵阳", "益阳", "郴州", "永州"]
years = list(range(2019, 2024))
rows = []

for i, city in enumerate(cities):
    code = f"0000{i:02d}"
    name = f"示例公司{i + 1}"
    listing_year = int(rng.integers(2013, 2018))
    base_assets = float(rng.uniform(8, 60))  # 亿元
    for t, year in enumerate(years):
        # 数字普惠金融指数逐年上升，城市间有差异
        dfi = 3.0 + i * 0.18 + t * 0.22 + float(rng.normal(0, 0.05))
        total_assets = base_assets * (1 + 0.12 * t) * float(rng.uniform(0.95, 1.05))
        leverage = float(rng.uniform(0.30, 0.70))
        roa = float(rng.normal(0.04, 0.05))
        revenue_growth = float(rng.normal(0.15, 0.20))
        rows.append([code, name, year, city, listing_year,
                     round(total_assets, 4), round(leverage, 4), round(roa, 4),
                     round(revenue_growth, 4), round(dfi, 4)])

df = pd.DataFrame(rows, columns=[
    "code", "name", "year", "city", "listing_year",
    "total_assets", "leverage", "roa", "revenue_growth", "dfi",
])
out = Path(__file__).resolve().parent / "sample_panel.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")
print("saved", out, df.shape)
