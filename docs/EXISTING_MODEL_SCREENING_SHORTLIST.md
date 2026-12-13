# EXISTING MODEL SCREENING SHORTLIST

日期：2026-12-13  
状态：**2 exploratory candidates / not strength ranking**

## Track A：同卡组策略改进

```text
CANDIDATES = 0
```

PPO-DETACHED 三 seed 参数身份已恢复，但独立统计 CI 跨零、+3pp 未达；  
PPO-FORMAL 无正效应；P6 未达 +3pp；不进入 Track A。

## Track B：实际模型+卡组组合

### B-1 cand9D6ER4 + 9d6e

```text
model   build/agents/cand9D6ER4/model.pt
sha256  925932956361bb6e878094df1146ff269a481013cdc586e30c2f558779f917b0
deck    1a990556e3537e3215eca66eea4bf1b95f465c5bbf63c45b31edba7975b86f6e
```

历史 15-cell：均值 54.0%，对 7e39 82%，对 0904 31%，self 38%。  
高方差、first 固定 0、deck 混杂；只能作为探索性筛选。

### B-2 candf5f8E + f5f8

```text
model   build/agents/candf5f8E/model.pt
sha256  5cbdea4f8455056c5d500deeeabd264e7d16f4e4dcb80471164d69d77d54768d
deck    e6dc1181e7bb1f6fa5c412804bd36404f992be8dd76793257149932b2cc49d08
```

历史 f5f8 同牌 H2H 64–75%，同牌行 +10.5pp（旧证据）；  
需要当前统一面板复核；不是已确认部署收益。

## 排除

```text
cand0904R1 — 固定参考/PPO 基础，不作为“升级候选”
cand26c6M  — 15-cell 22–32%，弱
P6-T1-I01  — +0.241pp CI 跨零
KT01       — R3 未授权
Detached   — 身份完整但无独立正效应
REP3_R1_D  — hash 等于 Base
```

本名单只代表筛选价值，不代表模型战力排名。
