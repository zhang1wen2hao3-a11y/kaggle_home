# HISTORICAL-MODEL-RANKING-1 REPORT

日期：2026-12-13  
状态：**B. EXISTING_MODEL_SCREENING_WARRANTED**  
范围：PPO 统计交叉验证、MODEL-SELECT-1、15×17 选择表、现有模型分组；0 新对局

## 0. 裁决

```text
PPO STATISTICS = INCONCLUSIVE（两种方法一致）
MODEL-SELECT-1 = EXECUTION_VALID / RANKING_DESCRIPTIVE_ONLY
MIXED LEAGUE 255 CELLS = 37 TABLE-RECOVERABLE / 87 UNVERIFIED / 131 INIT-OR-MISSING
GLOBAL PURE-MODEL RANKING = NOT_ESTABLISHED
SCREENING CANDIDATES = 2（EXPLORATORY）
```

总体：

```text
B. EXISTING_MODEL_SCREENING_WARRANTED
```

不是“已证明某模型更强”，而是有完整模型+卡组组合值得低成本筛选。

## 1. PPO 统计交叉验证

### E01

```text
pair-cluster       −0.227pp [−2.659,+2.250]
independent arm    −0.227pp [−3.705,+3.159]
verdict            INCONCLUSIVE
```

### E02

```text
pair-cluster       +1.31pp [−0.694,+3.333]
independent arm    +1.31pp [−0.889,+3.444]
per seed            +0.83 / +2.58 / +0.50
verdict            INCONCLUSIVE
```

`pair_id` 是实验块标识，不是已验证初始状态。  
worker 聚类：

```text
WORKER_CLUSTER = NOT_IDENTIFIABLE
```

两种方法没有改变结论；不能声称 +3pp 已被排除。

## 2. MODEL-SELECT-1

实际资产：

```text
games 1,500
invalid 0
cells 15 ×100
seat 750/750
first_player 0：1500/1500
models/decks manifest hashes present
runner dev/cal_worker.py
```

状态隔离：

```text
每个 task 新建 learner SearchAgent + Opp
未使用 mixed2 worker 的共享 Opp
```

因此：

```text
EXECUTION_INTEGRITY = PASS
STATE_ISOLATION = NO_SHARED_OPP
MODEL_IDENTITY = PASS（manifest hash）
DECK_IDENTITY = PASS（manifest hash）
SEAT_CONTROL = BALANCED
FIRST_CONTROL = NOT_CONTROLLED (all first=0)
RANKING_RELIABILITY = DESCRIPTIVE_ONLY
```

15-cell scores与历史报告一致：

```text
cand26c6M    22–32%（均弱）
cand0904R1   42–65%（对强对手 42/46，对9D6/3EAA 65/63）
cand9D6ER4   31–82%（方差极大）
```

不能把这 15 格解释为纯模型实力：  
每个 learner 使用自己的 deck；first player 恒为 0；不同对手组合不可直接合并。

## 3. 15×17 / Mixed League

`docs/the-pockmon-battle-choice-detail-strong.csv`：

```text
cells 255
INIT_ONLY_OR_MISSING 131
UNVERIFIED_CELL 87
RECOVERABLE_TABLE_ONLY 37
VERIFIED 0
```

原因：255 格只有表级胜率/样本量，没有逐局 raw；  
`n>=400` 的 37 格最多可称 table-recoverable，不能称 VERIFIED 实战证据。  
15×17 是**对手/卡组选择表**，不是全局模型强度排名。

## 4. 模型分组

```text
previous unique checkpoint hashes = 98（165 files）
```

同卡组可比较组：

```text
26c6：cand26c6M / cand26c6S / P6-T1-I01
0904：cand0904R1 / c0904R1
9d6e：cand9D6ER4 / cand9D6S3C
f5f8：candf5f8E / candf5f8S
```

不同卡组组合不能当纯模型差异。

## 5. 筛选候选

### Track B-1：cand9D6ER4 + 9d6e deck

```text
15-cell mean 54.0%
vs 7e39 82%；vs 0904 31%；self 38%
```

历史正向但高方差、first 固定 0；  
标记 `EXPLORATORY_SCREENING_CANDIDATE`。

### Track B-2：candf5f8E + f5f8 deck

```text
历史 f5f8 同牌 H2H 64–75%；同牌行 +10.5pp（旧证据）
```

需要当前统一面板复核；  
标记 `EXPLORATORY_SCREENING_CANDIDATE`。

不把 `cand0904R1` 列为“更强候选”；它是现有参考/PPO 基础模型。  
PPO-DETACHED 三 seed 身份已确认，但独立统计无正效应，不进入筛选短名单。

## 6. 直接回答

1. MODEL-SELECT-1 未发现跨局状态污染：每 task 新建 learner/Opp。
2. cand0904 作为 PPO 基础：在该 15-cell 校准内“对强对手较稳”仍成立；但不能证明它是全局最强模型。
3. cand9D6 的 54% 均值/82% 对7e39 优势不能作为纯模型优势；高方差且 first 未控制。
4. Mixed League：37 格 table-recoverable，87 unverified，131 init/missing，0 格有逐局 raw 的 fully verified。
5. 未发现新的 winner/seat 映射错误；发现 MODEL-SELECT first-player 恒0（控制缺失，不是映射错误）。
6. 98 个 unique parameter identity（沿用上轮 165 files 去重）。
7. 同卡组组至少 26c6/0904/9d6e/f5f8 四组。
8. 最值得筛选：cand9D6ER4、candf5f8E（exploratory）。
9. 是否可能无需重训提升部署战力：**未建立**，只能作为筛选假设。
10. 最小筛选预算：4 对手 × 4 cells × 25/arm ×2候选 ≈800 局；正式确认另计。
11. PPO 交叉验证不改变结论：E01/E02 均 INCONCLUSIVE。
12. 不能支持全局 CANDIDATES=0；存在 2 个 exploratory 候选。

## 7. 资源

```text
new games 0
battle_start 0
model forward 0
optimizer 0
remote OFF
```

不自动筛选/训练/部署。
