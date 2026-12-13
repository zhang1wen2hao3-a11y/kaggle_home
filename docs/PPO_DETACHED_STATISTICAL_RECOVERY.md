# PPO-DETACHED STATISTICAL RECOVERY

日期：2026-12-13  
eval_id：E02  
方法冻结：joint pair-cluster bootstrap，10,000，seed 20261218

## 实际数据

```text
rows                 8,640
invalid/ignored          0
deterministic pairs  3,600
stochastic pairs       720
```

## Deterministic deployment

| seed | pairs | base | candidate | difference | 95% CI |
|---|---:|---:|---:|---:|---:|
| 20261213 | 1,200 | .67833 | .68667 | +0.83pp | [−2.75,+4.33]pp |
| 20261214 | 1,200 | .67500 | .70083 | +2.58pp | [−0.83,+6.00]pp |
| 20261215 | 1,200 | .66833 | .67333 | +0.50pp | [−3.00,+4.00]pp |

固定三 seed 等权：

```text
difference       +1.3056pp（+1.31pp）
95% CI           [−0.694,+3.333]pp
```

原始：

```text
+1.31pp
[-0.70,+3.31]pp
```

## 解释

- 点估计复现。
- 三个 seed 方向：2 正 1 近零；没有把最好 seed 作为主指标。
- 总体 CI 跨 0，`+3pp` 未达到。
- 原结果不能推广到训练算法对所有 seed 的普遍效果。
- 原 paired 资格无效；本恢复用 pair cluster，不声称 true initial-state pairing。
- 随机策略为次要结果，未重算，不改变主要裁决。

## Base 共享

每个 seed 的 base 结果位于各自 seed 数据目录；未发现跨 seed 共用同一条 base 游戏记录。  
因此“共享 Base 重复观察”未确认。

## 裁决

```text
RECOVERED
CORRECTED_VERDICT = INCONCLUSIVE
```
