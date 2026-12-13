# MIXED LEAGUE CELL TRUST MATRIX

日期：2026-12-13  
来源：`docs/the-pockmon-battle-choice-detail-strong.csv`

## 总览

```text
cells                         255
INIT_ONLY_OR_MISSING          131
UNVERIFIED_CELL                87
RECOVERABLE_TABLE_ONLY         37
VERIFIED                         0
INVALID                          0
raw per-game                   NOT_AVAILABLE
```

## 分类规则

```text
INIT_ONLY_OR_MISSING
  driver=init 或 n=0

UNVERIFIED_CELL
  0<n<400 或只有强对强表内小样本

RECOVERABLE_TABLE_ONLY
  n>=400，但只有表级胜率，没有逐局 raw
```

`n>=400` 也不等于 VERIFIED 实战证据；只能称“表级可恢复”。

## 关键解释

15×17 是 **我方卡组 × 对手卡组 × 驾驶员** 的选择表，不是全局模型强度排名。  
不同格不可合并；不同卡组组合胜率不能解释为纯模型差异。  
`n=150` 的强对强格不能当作正式强度证据。

## 可支持的结论

```text
37 个 n>=400 格可作为候选筛选线索
87 个 n<400 格只能作探索
131 个 init/missing 无独立模型证据
```

不能回答“哪个模型全局最强”。

机器可读：

```text
data/historical_model_ranking_1/mixed_league_cell_audit.json
```
