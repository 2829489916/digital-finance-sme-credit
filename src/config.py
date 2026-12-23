# -*- coding: utf-8 -*-
"""全局路径与常量。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_EXTERNAL = ROOT / "data" / "external"
DATA_SAMPLE = ROOT / "data" / "sample"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"

for _d in (DATA_RAW, DATA_INTERIM, DATA_EXTERNAL, RESULTS, FIGURES):
    _d.mkdir(parents=True, exist_ok=True)

# Hadlock & Pierce (2010) SA 指数系数
SA_SIZE = -0.737
SA_SIZE2 = 0.043
SA_AGE = -0.040

# 样本期（可在命令行覆盖）
START_YEAR = 2019
END_YEAR = 2023

# 控制变量（基准回归用）
CONTROLS = ["leverage", "roa", "revenue_growth"]
