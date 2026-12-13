# EXISTING-MODEL-SCREENING-1 FINAL AUDIT

日期：2026-12-13  
总体：**A. EXISTING_MODEL_SCREEN_POSITIVE**

## 1. 执行

```text
planned formal         3,200
result files           3,200
unique game_id         3,200
COMPLETED              3,200
invalid                    0
first mismatch             0
seat mismatch              0
reset_bad                  0
model controlled       3,200
```

## 2. 预算

```text
qualification valid       64
qualification error        1（pre-battle; no battle）
formal                  3,200
reserve used                1
new battle_start        3,265
global after            8,479 / 8,510
```

## 3. 资产

四模型、四对手、卡组 hash 全部与 manifest 一致。

## 4. 结果

| model | score | 95% CI |
|---|---:|---:|
| A cand0904R1 | 59.375% | [56.125,62.625] |
| B cand26c6M | 25.938% | [23.125,28.812] |
| C cand9D6ER4 | 62.625% | [59.500,65.750] |
| D candf5f8E | 50.750% | [47.625,53.875] |

C−A：`+3.25pp`, CI `[−1.38,+7.75]`；2 opponent strata positive；  
`MATCHUP_RISK=true`（9D6 −23.0pp, 3EAA −12.5pp）。  
D−A：`−8.63pp`, CI `[−13.13,−4.13]`；negative。  
B−A：`−33.44pp`；weak baseline。

## 5. 裁决

```text
C = SCREEN_POSITIVE (exploratory)
D = SCREEN_NEGATIVE
B = WEAK_BASELINE
A = REFERENCE
```

C 的正向仅是固定四对手面板下的探索性信号；CI 跨 0，且存在镜像/3EAA 风险。  
不能称 C 已在全局或真实 meta 中更强。

## 6. 完整性

```text
EXECUTION = PASS
STATE_ISOLATION = PASS（每局新建 learner/Opp；reset evidence both 1）
MODEL_IDENTITY = PASS
DECK_IDENTITY = PASS
OUTCOME_MAPPING = PASS
BUDGET = PASS
```

`worker_id` 为计划 shard；实际进程 id 未记录：

```text
WORKER_CLUSTER = NOT_IDENTIFIABLE
```

## 7. 结论

```text
EXISTING-MODEL-SCREENING-1 = A
```

不自动启动确认阶段、训练或部署。
