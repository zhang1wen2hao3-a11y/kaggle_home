# MODEL REEVALUATION SHORTLIST V2

日期：2026-12-13  
状态：**0 candidates**

## 结论

```text
CANDIDATES = 0
```

在完成 E01/E02 独立恢复和 PPO-DETACHED 模型身份确认后，没有现有 checkpoint 同时满足：

```text
独立正效应
+ 完整部署身份
+ 明确信息增益
+ 合理成本
```

## 逐项

| model | 独立证据 | 结论 |
|---|---|---|
| Detached seed20261213 | +1.31pp CI [−0.69,+3.33] | 不显著，+3pp 未达 |
| Detached seed20261214 | +2.58pp CI [−0.83,+6.00] | 不显著，不选最高 seed |
| Detached seed20261215 | +0.50pp CI [−3.00,+4.00] | 不显著 |
| PPO-FORMAL iter10 | −0.23pp CI 跨零 | 无正效应 |
| P6-T1-I01 | +0.24pp CI 跨零 | +3pp 未达 |
| KT01 | 无有效实战 | R3 未授权 |
| REP3_R1_D | hash = Base | 非独立 |
| cand0904R1 | 参考模型 | 不是待验证候选 |

## 为什么 0009 不是候选

模型身份已恢复，但独立恢复结果没有支持收益；  
重新评价只会重复“CI 跨零”的已知信息，信息价值低。

## 不因旧评估失效而选模型

原 paired 资格失效不等于模型有效。  
恢复后的结论是 `INCONCLUSIVE`，不是 positive。

本名单不代表战力排名。
