# 数据目录说明

- `raw/`：akshare 抓取的原始数据（不提交到仓库，已在 .gitignore 中排除）。
- `interim/`：清洗后的面板数据 `panel.csv`（运行后生成，不提交）。
- `external/`：手工放置的外部数据，主要是北京大学数字普惠金融指数 `city_dfi.csv`。
- `sample/`：内置演示用示例数据，`--demo` 模式使用。

## 数字普惠金融指数下载

前往[北京大学数字金融研究中心](https://idf.pku.edu.cn/)下载市级指数（2011—最新年份），
整理为 `data/external/city_dfi.csv`，列名为：`province,city,year,dfi`。

`city` 需与企业注册地城市一致（地级市或直辖市）。指数文件受版权保护，请勿提交到公开仓库。
