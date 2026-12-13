# PPO STATISTICAL RECOVERY CROSSCHECK

日期：2026-12-13  
状态：**METHOD-SENSITIVE CI / SAME VERDICT**

## E01 PPO-FORMAL

| 方法 | point | 95% CI |
|---|---:|---:|
| pair-cluster (prior) | −0.227pp | [−2.659,+2.250] |
| arm-independent | −0.227pp | [−3.705,+3.159] |
| worker-cluster | — | NOT_IDENTIFIABLE |

## E02 PPO-DETACHED

| 方法 | point | 95% CI |
|---|---:|---:|
| pair-cluster (prior) | +1.31pp | [−0.694,+3.333] |
| arm-independent | +1.31pp | [−0.889,+3.444] |
| worker-cluster | — | NOT_IDENTIFIABLE |

Per seed independent：

```text
20261213 +0.83pp [−4.42,+6.17]
20261214 +2.58pp [−2.75,+7.75]
20261215 +0.50pp [−4.75,+5.75]
```

## 解释

- pair_id 是实验块，不是已验证的同一初始状态。
- pair-cluster 保留 Base/Candidate 的块内协方差；arm-independent 不使用 pair 关联。
- 两者点估计相同，CI 不同；结论都跨 0。
- 没有 worker 身份/顺序，worker-cluster `NOT_IDENTIFIABLE`。
- 不能把 `+3pp` 说成已被排除：E02 两种方法 CI 上界均 >3pp。
- E01 不满足 +3pp 点估计/支持；也不能据此证明负效应。

## 裁决

```text
E01 INCONCLUSIVE
E02 INCONCLUSIVE
PPO STATISTICS CROSSCHECK = DOES_NOT_CHANGE_VERDICT
```
