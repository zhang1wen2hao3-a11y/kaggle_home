# PPO-FORMAL STATISTICAL RECOVERY

日期：2026-12-13  
eval_id：E01  
原始：−0.227pp，95% CI [−2.682,+2.205]pp  
方法冻结：pair-cluster bootstrap，10,000，seed 20261218

## 实际数据

```text
base rows        2,200
candidate rows   2,200
pairs            2,200
invalid/ignored      0
base mean        0.217273
candidate mean   0.215000
difference       −0.002273（−0.227pp）
95% CI           [−2.659,+2.250]pp
```

## 解释

- 点估计与原始报告相同（舍入）。
- CI 略宽，但仍跨 0。
- `PAIRING_NOT_QUALIFIED`：没有证明双方共享同一初始状态；本恢复使用 pair block 聚类，**不是**继续使用 paired 优势。
- 结论仍为 `INCONCLUSIVE`；`+3pp` 未达到。
- 不将 `INCONCLUSIVE` 改写为“无收益”。

## 执行前提

当前源码 `remote_eval_worker.py` 每局新建 `R.Opp`，未发现确认的跨局共享 Opp。  
历史实际执行版本不能完全证明；V1 hash 仍保持原冻结版。

## 裁决

```text
RECOVERED
CORRECTED_VERDICT = INCONCLUSIVE
```
