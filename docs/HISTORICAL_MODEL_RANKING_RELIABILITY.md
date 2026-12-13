# HISTORICAL MODEL RANKING RELIABILITY

日期：2026-12-13

## 1. E01/E02 恢复后

PPO-FORMAL：

```text
−0.227pp, CI [−2.659,+2.250]
INCONCLUSIVE
```

PPO-DETACHED：

```text
+1.31pp, CI [−0.694,+3.333]
INCONCLUSIVE / +3pp not met
```

两者恢复后的结论与原始方向一致，但原 paired CI 不能继续使用。

## 2. P6

```text
+0.241pp, CI [−1.120,+1.602]
INCONCLUSIVE / +3pp not met
FORMAL_LIFECYCLE_COMPLETENESS = FAIL
```

不能把 P6 排名为优于 Base；也不能证明更差。

## 3. MODEL-SELECT-1 / Mixed League

本阶段没有足够时间完成原始生成路径逐项追溯：

```text
AUDIT_STATUS = NOT_COMPLETED
```

因此：

```text
cand0904 / cand9D6 的历史优势是否仍可信 = UNVERIFIED
Mixed League 排名是否仍有可靠依据 = UNVERIFIED
```

原因不是发现它们无效，而是缺少：
- 原始 eval_id 到 runner/ledger 的完整映射；
- 实际 opponent/seat 权重；
- 模型+卡组混合的可比面板；
- 历史 worker 顺序。

## 4. 不得

```text
把不同卡组组合胜率当纯模型能力
把文件数当独立模型数
把 INCONCLUSIVE 当 NO_BENEFIT
把未审计当已证明无效
```

## 5. 当前排名结论

```text
E01/E02 已恢复，没有新的正收益证据
P6 仍 INCONCLUSIVE
MODEL-SELECT/Mixed League 未完成
```

因此没有模型可基于历史排名获得新的“强模型”地位。
