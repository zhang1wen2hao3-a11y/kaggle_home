# HISTORICAL-MODEL-RANKING-1 FINAL AUDIT

日期：2026-12-13  
总体：**B. EXISTING_MODEL_SCREENING_WARRANTED**

## 1. PPO 交叉验证

```text
E01  pair cluster −0.227pp [−2.659,+2.250]
     independent  −0.227pp [−3.705,+3.159]
E02  pair cluster +1.31pp [−0.694,+3.333]
     independent  +1.31pp [−0.889,+3.444]
worker cluster  NOT_IDENTIFIABLE
```

结论不变：E01/E02 均 `INCONCLUSIVE`。  
不能声称 +3pp 已排除；E02 上界 >3pp。

## 2. MODEL-SELECT-1

```text
games 1,500; invalid 0
seat 750/750
first_player 0: 1500/1500
new learner/Opp per task
```

裁决：

```text
EXECUTION_INTEGRITY = PASS
STATE_ISOLATION = PASS (no shared Opp)
MODEL_IDENTITY = PASS
DECK_IDENTITY = PASS
FIRST_CONTROL = NOT_CONTROLLED
RANKING_RELIABILITY = DESCRIPTIVE_ONLY
```

## 3. Mixed League

```text
cells 255
init/missing 131
unverified 87
table-recoverable 37
fully verified 0
```

15×17 不是全局模型排名；不能把不同卡组格合并。

## 4. 资产

```text
165 files → 98 unique hashes（沿用上轮）
same-deck groups: 26c6 / 0904 / 9d6e / f5f8
```

## 5. 筛选

```text
Track A = 0
Track B = 2 exploratory
  cand9D6ER4 + 9d6e
  candf5f8E + f5f8
```

不是已确认强模型。  
不选 cand0904 作为“升级候选”；它是参考。
PPO-DETACHED 三 seed 身份保留，但无独立正效应，不进短名单。

## 6. 最终

```text
HISTORICAL MODEL RANKING = NOT_ESTABLISHED AS GLOBAL
MODEL-SELECT = DESCRIPTIVE
PPO VERDICT = UNCHANGED
SCREENING CANDIDATES = 2
```

不自动筛选/训练/部署。
