# HISTORICAL-EVAL-RELIABILITY-1R REPORT

日期：2026-12-13  
状态：**B. STATISTICS_RECOVERED_NO_REEVALUATION_WARRANTED**  
范围：E01/E02 实际恢复、PPO-DETACHED 身份、NEXTGEN-1B 路径、模型短名单 V2；0 新对局

## 0. 裁决

```text
HISTORICAL_EVAL_RELIABILITY_1R = B
STATISTICS_RECOVERED = E01, E02
NO_REEVALUATION_WARRANTED = true
```

E04/E07 仍为无效；E06/E08 仍为无正式结果；  
MODEL-SELECT-1 / Mixed League 未完成本轮追溯，保持 UNVERIFIED。

## 1. E01 PPO-FORMAL 恢复

```text
pairs             2,200
invalid               0
original          −0.227pp [−2.682,+2.205]
recovered         −0.227pp [−2.659,+2.250]
method            pair-cluster bootstrap, 10,000, seed 20261218
verdict           INCONCLUSIVE
```

不继续使用 true paired 资格；恢复使用 block cluster。结论未改变。

## 2. E02 PPO-DETACHED 恢复

```text
rows              8,640
invalid               0
deterministic pairs 3,600
```

| seed | difference | 95% CI |
|---|---:|---:|
| 20261213 | +0.83pp | [−2.75,+4.33] |
| 20261214 | +2.58pp | [−0.83,+6.00] |
| 20261215 | +0.50pp | [−3.00,+4.00] |
| equal seed | +1.31pp | [−0.694,+3.333] |

原报告 +1.31pp CI [−0.70,+3.31] 被复现；  
仍不显著，`+3pp` 未达到。

## 3. PPO-DETACHED 模型身份

三个正式 candidate：

```text
20261213 seed0_candidate.pt  22f013ed…  txn 0009
20261214 iter2_model.pt      7ccbfe8d…  txn 0010
20261215 seed2_candidate.pt  38dd3ec4…  txn 0008
```

逐 tensor 比较：

```text
all 127 keys equal
all shapes/dtypes equal
parameter_content_identical = true
```

`after.pt` 与 candidate 的文件 hash 不同，但模型参数内容相同；  
`0009_after.pt` 不是正式评价文件本身，其参数 == `seed0_candidate.pt`。

## 4. NEXTGEN-1B

1A：

```text
opps 字典在 128 局外复用
CONFIRMED_STATE_LEAKAGE
```

1B：

```text
nextgen1b_collect.py 每个 task 新建 Opp
未发现 1A 数据进入 1B
DATA_GENERATION_VERIFIED_WITHIN_SCOPE
```

因此 1B 的 Q 负结果保留，但只限该 screen；  
不启动 1B-B。

## 5. 模型排名

```text
E01/E02 恢复后无新的正收益
P6 仍 INCONCLUSIVE
MODEL-SELECT-1 / Mixed League NOT_COMPLETED
```

cand0904 / cand9D6 的历史优势仍 `UNVERIFIED`，不宣称仍可信或已失效。  
不能把不同卡组组合当纯模型能力排名。

## 6. 重评候选

```text
CANDIDATES = 0
```

Detached 三 seed 虽然身份恢复，但独立统计仍 CI 跨零、+3pp 未达；  
重新评价信息价值低。  
PPO-FORMAL 无正效应；P6 未达 +3pp；KT01 R3 未授权。

## 7. 资源

```text
new games        0
battle_start     0
model forward    0
optimizer        0
remote           OFF
checkpoints      3 parameter comparisons
```

## 8. 直接回答

1. E01 可恢复；已恢复为 INCONCLUSIVE。
2. E02 可恢复；已恢复为 INCONCLUSIVE。
3. E01 −0.227pp [−2.659,+2.250]；E02 +1.31pp [−0.694,+3.333]。
4. 三个 seed 身份均可识别。
5. `0009_after.pt` 参数内容 == `seed0_candidate.pt`，文件封装不同。
6. 1B 未发现数据生成污染；1A 有污染但未进入 1B。
7. MODEL-SELECT-1 本轮未完成，UNVERIFIED。
8. Mixed League 本轮未完成，UNVERIFIED。
9. REP3/P6 原关闭依据未改变。
10. 没有最值得重评的现有模型。
11. 最小合理重评预算 = 0（不启动）。
12. 无必要重训。

## 9. 交付索引

- [REPORT](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_EVAL_RELIABILITY_1R_REPORT.md>)
- [FINAL AUDIT](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_EVAL_RELIABILITY_1R_FINAL_AUDIT.md>)
- [PPO FORMAL RECOVERY](</home/zhang/code/kaggle/the-pokemon-company/docs/PPO_FORMAL_STATISTICAL_RECOVERY.md>)
- [PPO DETACHED RECOVERY](</home/zhang/code/kaggle/the-pokemon-company/docs/PPO_DETACHED_STATISTICAL_RECOVERY.md>)
- [DETACHED IDENTITY](</home/zhang/code/kaggle/the-pokemon-company/docs/PPO_DETACHED_MODEL_IDENTITY.md>)
- [NEXTGEN INTEGRITY](</home/zhang/code/kaggle/the-pokemon-company/docs/NEXTGEN_DATA_GENERATION_INTEGRITY.md>)
- [RANKING RELIABILITY](</home/zhang/code/kaggle/the-pokemon-company/docs/HISTORICAL_MODEL_RANKING_RELIABILITY.md>)
- [SHORTLIST V2](</home/zhang/code/kaggle/the-pokemon-company/docs/MODEL_REEVALUATION_SHORTLIST_V2.md>)
- [PROTOCOL V2](</home/zhang/code/kaggle/the-pokemon-company/docs/MODEL_REEVALUATION_PROTOCOL_DRAFT_V2.md>)

不自动重评/训练/部署。
