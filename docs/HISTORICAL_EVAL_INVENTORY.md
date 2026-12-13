# HISTORICAL EVAL INVENTORY

日期：2026-12-13  
范围：高价值历史评估 12 项；不是完整历史清单

| eval_id | experiment | design | games | reported effect | trust |
|---|---|---|---:|---|---|
| E01 | PPO-FORMAL-1 | paired claims | 4,400 | −0.227pp [−2.682,+2.205] | B recoverable |
| E02 | PPO-DETACHED-MULTISEED-1 | paired claims | 8,640 | +1.31pp [−0.70,+3.31] | B recoverable |
| E03 | P6-T1-I01 | fixed 17-cell | 13,600 | +0.241pp [−1.120,+1.602] | C unverified |
| E04 | NEXTGEN-1A | randomized | 128 | qualification | D invalid |
| E05 | NEXTGEN-1B-A | randomized | 3,136 | Q gain +0.00417 | A within scope |
| E06 | SM-KT01-2 | paired blocked | 0 | n/a | D invalid |
| E07 | SM-KT01-2U-R1 | independent | 4,800 started / 4,794 valid | +0.23pp [−1.23,+1.73] | D invalid |
| E08 | SM-KT01-2U-R2 | aborted | 60 started / 0 results | n/a | D invalid |
| E09 | SLOWKING-CAPABILITY-1 | descriptive | 136 | no verified defect | B partial |
| E10 | EVAL-INFRA-QUALIFICATION-1R | qualification | 48 | V1 | A |
| E11 | BTI-1-Pilot-R1 | matched pilot | 1,200 | D−B −0.1122 | C |
| E12 | PPO-MIXED-2-PILOT | closed diagnostic | 0 | n/a | C |

原始报告、raw results、manifest、ledger 保留；本阶段 0 新对局。

## 字段说明

`E01/E02` 的 paired CI 不能按原配对统计使用。  
`E03` 的 lifecycle 记录缺失，但 raw 13,600 存在。  
`E04/E07` 有已确认的 opponent 状态复用。  
`E08` 是预算违规停止，不是模型效果结果。  
`E09` 的 136 局执行在修改版 contracts 上；V1 已恢复但数据不追溯资格。

机器可读：

```text
data/historical_eval_reliability_1/eval_inventory.json
```
