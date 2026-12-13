# EXISTING MODEL SCREENING PROTOCOL DRAFT

日期：2026-12-13  
状态：**DRAFT / NOT AUTHORIZED / NOT EXECUTED**

## 1. 目的

区分：

```text
Track A  同卡组策略比较
Track B  实际模型+卡组组合筛选
```

本次只有 Track B 的 2 个探索候选。

## 2. 固定合同

```text
reference      cand0904R1 + its deck
candidates     cand9D6ER4 + 9d6e
               candf5f8E + f5f8
opponents      7e39, 0904, 9D6, 3EAA, E1D7（固定）
cells          4 opponents × 4 seat/first 或 5 opponents × seat
state         双方每局显式 reset
design         independent, unpaired
metric         cell-equal score difference
```

实际对手面板必须冻结到 manifest；不能按结果换对手。

## 3. 阶段

### Stage 1 screening

```text
2 candidates × (1 candidate arm + 1 base arm)
4 opponents × 4 cells × 25 games/cell/arm
= 2 × 800 = 1,600 games
```

筛选只回答“是否值得进入确认”，不做正式显著性证明。

### Stage 2 confirmatory

仅对通过筛选的候选：

```text
4 opponents × 4 cells × 100 games/cell/arm
= 3,200 games per candidate
```

Base 可共享但必须是独立游戏；不能把同一 Base 游戏重复当独立观察。

## 4. 预注册

```text
screen pass: point >= +1pp and no execution failure
confirm target: +3pp; CI reported
multiple candidates: Holm or pre-specified ordering
stop: fixed n; no optional stopping
```

筛选与确认数据分离；筛选阶段最高点估计不能直接作为正式收益。

## 5. 成本

历史吞吐约 35 games/min：

```text
1,600 games ≈ 45 min
3,200 games ≈ 90 min
```

实际 wall 受对手/长局影响；本地/远端成本需另授权。

## 6. 资格

- 两个候选均为现有 agent dir；
- 需要在真实 Engine 上验证每局 reset、seat/first、控制归属；
- 原 V1 覆盖 NormalAgent/TopSearchAgent，不自动覆盖所有候选；
- 不修改冻结依赖。

## 7. 不执行

```text
new games = 0
battle_start = 0
optimizer = 0
remote = OFF
```

不自动启动筛选或训练。
