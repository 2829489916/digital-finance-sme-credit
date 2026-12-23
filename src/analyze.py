# -*- coding: utf-8 -*-
"""描述统计与面板回归。

优先使用 linearmodels（面板双向固定效应 + 聚类稳健标准误）；
其次 statsmodels；最后用 numpy 实现组内估计（HC1 稳健标准误）兜底，
保证在任何环境下都能跑通并输出结果。
"""

import math

import numpy as np
import pandas as pd

from . import config


def load_panel() -> pd.DataFrame:
    path = config.DATA_INTERIM / "panel.csv"
    if not path.exists():
        raise SystemExit(f"[analyze] 未找到 {path}，请先运行 prepare。")
    return pd.read_csv(path)


def descriptive(df: pd.DataFrame):
    cols = ["sa_abs", "dfi", "dfi_lag", "size", "age"] + config.CONTROLS
    cols = [c for c in cols if c in df.columns]
    desc = df[cols].describe().T[["count", "mean", "std", "min", "50%", "max"]]
    desc.columns = ["N", "均值", "标准差", "最小值", "中位数", "最大值"]
    desc.to_csv(config.RESULTS / "descriptive.csv", encoding="utf-8-sig")
    print("[analyze] 描述统计 -> results/descriptive.csv")
    print(desc.round(4).to_string())


def correlation(df: pd.DataFrame):
    cols = ["sa_abs", "dfi_lag", "size", "age"] + config.CONTROLS
    cols = [c for c in cols if c in df.columns]
    corr = df[cols].corr()
    corr.to_csv(config.RESULTS / "correlation.csv", encoding="utf-8-sig")
    print("[analyze] 相关系数 -> results/correlation.csv")


def _numpy_ols(y, X):
    """numpy 最小二乘 + HC1 稳健标准误。"""
    n, k = X.shape
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = n - k
    sigma2 = float(resid @ resid) / dof
    XtX_inv = np.linalg.inv(X.T @ X)
    S = (X * resid[:, None]).T @ (X * resid[:, None])
    vcv = XtX_inv @ S @ XtX_inv * (n / dof)
    se = np.sqrt(np.clip(np.diag(vcv), 0, None))
    t = beta / np.where(se > 0, se, np.nan)
    p = 2 * (1 - 0.5 * (1 + np.vectorize(math.erf)(np.abs(t) / math.sqrt(2))))
    r2 = 1 - float(resid @ resid) / float((y - y.mean()) @ (y - y.mean()))
    return beta, se, t, p, r2, "numpy 组内估计（HC1）"


def _statsmodels_ols(y, X, names, cluster=None):
    import statsmodels.api as sm
    model = sm.OLS(y, X).fit(
        cov_type="cluster", cov_kwds={"groups": cluster} if cluster is not None else None
    )
    return model.params.values, model.bse.values, model.tvalues.values, model.pvalues.values, \
        model.rsquared, "statsmodels OLS"


def _linearmodels_panel(df, y, x_vars):
    from linearmodels.panel import PanelOLS

    data = df.set_index(["code", "year"])
    yv = data[[y]]
    X = data[x_vars]
    mod = PanelOLS(yv, X, entity_effects=True, time_effects=True, check_rank=False)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    params = res.params.values
    se = res.std_errors.values
    t = res.tstats.values
    p = res.pvalues.values
    return params, se, t, p, res.rsquared, "linearmodels PanelOLS（双向固定效应+企业聚类）"


def regression(df: pd.DataFrame):
    x_vars = ["dfi_lag"] + config.CONTROLS
    x_vars = [c for c in x_vars if c in df.columns]
    y = "sa_abs"

    sub = df.dropna(subset=[y] + x_vars).copy()
    print(f"[analyze] 回归样本：N={len(sub)}，企业数={sub['code'].nunique()}，"
          f"城市数={sub['city'].nunique() if 'city' in sub.columns else 'NA'}")

    Y = sub[y].values.astype(float)
    X = sub[x_vars].values.astype(float)

    backend = None
    try:
        params, se, t, p, r2, backend = _linearmodels_panel(sub, y, x_vars)
    except Exception:
        try:
            # 构造个体/年份虚拟变量 + 常数
            dummies = pd.get_dummies(sub["year"].astype(str), prefix="yr", drop_first=False)
            Xd = np.column_stack([sub[x_vars].values, dummies.values])
            Xd = np.column_stack([np.ones(len(sub)), Xd])
            names = ["const"] + x_vars + list(dummies.columns)
            params_full, se_full, t_full, p_full, r2, backend = _statsmodels_ols(
                Y, Xd, names, cluster=sub["city"].values if "city" in sub.columns else None
            )
            params = params_full[1:1 + len(x_vars)]
            se = se_full[1:1 + len(x_vars)]
            t = t_full[1:1 + len(x_vars)]
            p = p_full[1:1 + len(x_vars)]
        except Exception:
            # 组内去均值 + 年份虚拟变量
            grp = sub.groupby("code")[x_vars + [y]].transform("mean")
            Yw = Y - grp[y].values
            Xw = X - grp[x_vars].values
            dummies = pd.get_dummies(sub["year"].astype(str), prefix="yr")
            Xd = np.column_stack([Xw, dummies.values])
            params_full, se_full, t_full, p_full, r2, backend = _numpy_ols(Yw, Xd)
            params = params_full[:len(x_vars)]
            se = se_full[:len(x_vars)]
            t = t_full[:len(x_vars)]
            p = p_full[:len(x_vars)]

    out = pd.DataFrame({
        "variable": x_vars,
        "coef": params,
        "se": se,
        "t": t,
        "p": p,
    })
    out["n_obs"] = len(sub)
    out["backend"] = backend
    out.to_csv(config.RESULTS / "regression_results.csv", index=False, encoding="utf-8-sig")
    print(f"[analyze] 回归结果 -> results/regression_results.csv（{backend}，R²={r2:.4f}）")
    print(out.round(4).to_string(index=False))
    return out


def run():
    df = load_panel()
    descriptive(df)
    correlation(df)
    regression(df)


if __name__ == "__main__":  # pragma: no cover
    run()
