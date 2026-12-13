# HISTORICAL RESEARCH CLOSURE REVIEW

日期：2026-12-13  
只修改证据状态，不重新开启路线

| route | closure reason | supporting evals | current status |
|---|---|---|---|
| BC / human-supervised | 离线/guardrail/负 pilot | E11, BTI | CLOSURE_SUPPORTED_BY_NON_EVAL_EVIDENCE |
| P6-T1-I01 | +3pp 未达，CI 跨零 | E03 | CLOSURE_SUPPORTED_BY_NON_EVAL_EVIDENCE |
| PPO-FORMAL-1 | 负效应 + 固定配置 | E01 | CLOSURE_EVIDENCE_WEAKENED（paired invalid） |
| PPO-DETACHED-MULTISEED-1 | 不显著、未达 +3pp | E02 | CLOSURE_EVIDENCE_WEAKENED（paired invalid） |
| PPO-MIXED-2-PILOT | 诊断完成，部署未建立 | E12 | CLOSURE_SUPPORTED_BY_NON_EVAL_EVIDENCE |
| KT01 | R1 污染、R2 预算 | E06/E07/E08 | INSUFFICIENT_EVIDENCE_TO_REASSESS |
| NEXTGEN-1A | 资格实验 | E04 | CLOSURE_EVIDENCE_WEAKENED（state leak） |
| NEXTGEN-1B-A | Q screen 负 | E05 | CLOSURE_STILL_SUPPORTED |
| Search/SWA/fusion | Engine 能力/互补性/离线 | E10 + reports | CLOSURE_SUPPORTED_BY_NON_EVAL_EVIDENCE |

## 关键区分

```text
训练机制被可靠否定 ≠ 被失效实战评估否定
离线目标未达到 ≠ 实战等效
INCONCLUSIVE ≠ NO_BENEFIT
```

## 影响

PPO-FORMAL / PPO-DETACHED 的关闭依据中，**实战 paired CI** 不再可靠；  
但两者也没有独立确认的正向效果，因此不自动重开。

KT01 仍无有效实战证据，不能声称建立或否定收益。

## 不自动

```text
不重开任何训练
不启动 KT01 R3
不启动 PPO-3C
```

机器可读：

```text
data/historical_eval_reliability_1/research_closure_review.json
```
