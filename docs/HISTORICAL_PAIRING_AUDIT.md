# HISTORICAL PAIRING AUDIT

日期：2026-12-13

## 1. 结论

真正初始状态配对必须同时证明：

```text
同一实际初始状态
同一随机世界或协议允许的构造
模型/卡组/seat 对应
唯一 pair_id
```

相同外部 seed、seat、first player 不足。

## 2. 审计结果

| eval | 原设计 | 实际证据 | 状态 |
|---|---|---|---|
| E01 PPO-FORMAL | 声称 2,200 pairs | Engine `battle_start` 无 seed；无同状态快照 | PAIRING_INVALID |
| E02 PPO-DETACHED | 3,600 deterministic pairs | 同上；pair id 不是初始状态证明 | PAIRING_INVALID |
| E06 KT01-2 | 计划 paired | 运行前因 Engine 无 seed 阻塞 | PAIRING_INVALID / 0 games |
| E03 P6 | 固定 17 格 | 独立/分块，非严格同状态 | INDEPENDENT_OR_UNVERIFIED |
| E04 NEXTGEN-1A | randomized | 独立分配；不是 paired | INDEPENDENT_DESIGN |
| E05 NEXTGEN-1B-A | randomized | 独立/Top1-vs-Top2 分配 | INDEPENDENT_DESIGN |
| E07 KT01-2U | 独立 | 明确 unpaired | INDEPENDENT_DESIGN |
| E11 BTI | matched pilot | 匹配依据未完整 | PAIRING_UNVERIFIED |

## 3. 影响

E01/E02 的原 CI 不能按 paired 差使用。  
这不等于原始结果没有信息：可尝试按独立游戏重新估计，但本阶段未完成重算。

```text
RECOVERABLE_AS_INDEPENDENT = 2
RECOVERY_COMPLETED = 0
```

## 4. 不得

```text
把同 seed/seat/first 当同初始状态
把 pair_id 当同状态证明
把分块匹配当真正配对
因配对失效自动作废独立设计
```

机器可读：

```text
data/historical_eval_reliability_1/pairing_audit.json
```
