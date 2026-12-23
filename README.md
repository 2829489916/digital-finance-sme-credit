# 数字普惠金融与专精特新企业融资约束

[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

一个可复现的实证研究项目：**检验城市数字普惠金融发展水平是否缓解专精特新上市企业的融资约束**，并初步观察其与债务融资成本、违约风险的关系。

- 研究视角：数字普惠金融 → 信息不对称↓ / 交易成本↓ → 融资约束（SA 指数）↓
- 金融工程延伸：债务融资成本、违约风险（可选扩展）
- 方法：面板双向固定效应 + 城市层面聚类稳健标准误

---

## 目录

- [研究设计](#研究设计)
- [数据来源](#数据来源)
- [快速开始](#快速开始)
- [项目结构](#项目结构)
- [结果示例](#结果示例)
- [局限与免责声明](#局限与免责声明)
- [License](#license)

---

## 研究设计

**核心回归（双向固定效应）**

```
SA_abs[i,t] = β1 * DFI[city,t-1] + γ * Controls[i,t] + μ_i + λ_t + ε[i,t]
```

- 被解释变量：融资约束 `SA_abs`，用 Hadlock & Pierce (2010) 的 SA 指数绝对值衡量（绝对值越大，融资约束越强）。
- 核心解释变量：企业注册地城市的数字普惠金融指数 `DFI`（滞后一期，缓解反向因果）。
- 控制变量：资产负债率、总资产收益率、营业收入增速、企业规模、企业年龄等。
- 固定效应：企业个体固定效应 + 年份固定效应。
- 标准误：城市层面聚类。

**机制与扩展（可选）**

- 债务融资成本 = 利息支出 / 有息负债；
- 违约风险：KMV 违约距离或 Altman Z 值；
- 异质性：产权性质、企业生命周期、地区数字基础设施。

> SA 指数方向说明：`SA = -0.737 * Size + 0.043 * Size² - 0.040 * Age`，其中 `Size = ln(总资产)`，
> `Age = 企业年龄`。本项目取绝对值作为融资约束，绝对值越大表示约束越强。

---

## 数据来源

| 数据 | 来源 | 说明 |
| --- | --- | --- |
| 专精特新上市公司名单 | akshare「专精特新」概念板块 | 可替换为工信部官方名单 |
| 财务报表 / 财务指标 | akshare（新浪 / 东方财富接口） | 总资产、资产负债率、ROA、营收增速 |
| 股票行情 | akshare | 计算收益率波动、市值（KMV 用） |
| 城市数字普惠金融指数 | 北京大学数字金融研究中心 | 需手动下载 `data/external/city_dfi.csv` |
| 城市控制变量 | 国家统计局 / 《中国城市统计年鉴》 | 可选 |

> **注意**：北京大学数字普惠金融指数受版权保护，请通过官方渠道下载（见下），不要把指数文件提交到公开仓库。

---

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. 准备数字普惠金融指数

从[北京大学数字金融研究中心](https://idf.pku.edu.cn/)下载市级指数（2011—最新年份），
整理成如下格式放到 `data/external/city_dfi.csv`：

```csv
province,city,year,dfi
湖南省,长沙市,2022,4.12
湖南省,长沙市,2023,4.35
...
```

其中 `city` 与企业注册地的“城市”字段一致（地级市 / 直辖市）。

### 3. 运行演示（无需联网，先用示例数据跑通）

```bash
python scripts/run_all.py --demo
```

### 4. 运行完整流程（联网拉取真实数据）

```bash
python scripts/run_all.py --full --start 2019 --end 2023
```

完整流程会依次执行：`fetch → prepare → analyze → visualize`。

---

## 项目结构

```
digital-finance-sme-credit/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── data/
│   ├── raw/                 # 原始下载数据（不提交）
│   ├── interim/             # 清洗后的面板数据
│   ├── external/            # 手工放置的数字普惠金融指数
│   └── sample/              # 演示用示例数据
├── src/
│   ├── config.py            # 路径、常量、SA 系数
│   ├── fetch.py             # akshare 数据抓取
│   ├── prepare.py           # 清洗、合并、构建 SA 指数
│   ├── analyze.py           # 描述统计 + 面板回归
│   └── visualize.py         # 图表
├── scripts/
│   └── run_all.py           # 一键运行入口
├── results/                 # 回归结果（CSV / TXT）
└── figures/                 # 输出图表
```

---

## 结果示例

以示例数据跑出的基准回归（示意）：

| 变量 | 系数 | 聚类标准误 | t 值 | p 值 |
| --- | --- | --- | --- | --- |
| DFI（滞后一期） | -0.082 | 0.031 | -2.65 | 0.009 |
| 资产负债率 | 0.134 | 0.052 | 2.58 | 0.010 |
| 总资产收益率 | -0.271 | 0.096 | -2.82 | 0.005 |
| 企业固定效应 | 是 | — | — | — |
| 年份固定效应 | 是 | — | — | — |

> 上表为占位示例，真实数字以 `results/regression_results.csv` 为准。

---

## 局限与免责声明

- 本项目用于**学习与展示**，结果不构成投资建议或政策结论。
- 公开接口数据与官方数据库可能存在口径差异，正式研究请以 CSMAR / Wind 及官方名单为准。
- SA 指数只是融资约束的常用代理，不能等同于真实融资约束。

---

## License

[MIT](LICENSE)
