# EXISTING-MODEL-SCREENING-1 REPORT

日期：2026-12-13  
总体裁决：**A. EXISTING_MODEL_SCREEN_POSITIVE**  
范围：固定四模型 × 四对手 × 四 seat/first 格；3,200 局正式筛选

## 0. 结论

```text
C = cand9D6ER4 + 9d6e deck
  SCREEN_POSITIVE (exploratory)
  delta vs A = +3.25pp
  95% CI [-1.38,+7.75]pp
  2 opponent strata positive
  MATCHUP_RISK = true（vs 9D6 −23.0pp, vs 3EAA −12.5pp）

D = candf5f8E + f5f8 deck
  SCREEN_NEGATIVE
  delta vs A = −8.63pp
  CI [-13.13,−4.13]pp

B = cand26c6M
  baseline reference; −33.44pp vs A

A = cand0904R1
  reference
```

`SCREEN_POSITIVE` 只代表 C 值得独立确认，不代表已证明更强；  
`SCREEN_NEGATIVE` 不代表 D 已证明在所有环境无收益。

## 1. 资产

四个候选/参考 hash 与 G0 指定值一致；四个对手 hash 也经 manifest 核对。

```text
A cand0904R1 4b5036ae… deck 74058148…
B cand26c6M  9921a904… deck eacc5270…
C cand9D6ER4 92593295… deck 1a990556…
D candf5f8E  5cbdea4f… deck e6dc1181…
```

对手：

```text
7e39S  a461c5bc…
E1D7R4 3837ca47…
9D6ER4 92593295…
3EAAR1 4e26d986…
```

C 对 9D6ER4 为镜像对阵；保留并标记。

## 2. 执行与完整性

```text
formal planned        3,200
formal result files   3,200
unique game_id        3,200
COMPLETED             3,200
invalid                   0
first mismatch            0
seat mismatch             0
reset_bad                 0
model_control      3,200 MODEL_CONTROLLED
```

每个模型 800 局；每个模型×对手 200 局；64 个 model×opp×cell 格各 50 局。

模型/卡组/对手 hash 全部匹配任务 manifest。

## 3. 主要结果

固定四对手、四 cell 等权 draw-half score：

| model | score | 95% CI | raw wins | draws |
|---|---:|---:|---:|---:|
| A cand0904R1 | 59.375% | [56.125,62.625] | 59.375% | 0 |
| B cand26c6M | 25.938% | [23.125,28.812] | 25.625% | 5 |
| C cand9D6ER4 | 62.625% | [59.500,65.750] | 62.625% | 0 |
| D candf5f8E | 50.750% | [47.625,53.875] | 50.750% | 0 |

相对 A：

| candidate | delta | 95% CI | positive opponents | worst opponent | screen |
|---|---:|---:|---:|---:|---|
| B | −33.44pp | [−37.88,−28.94] | 0 | −41.0pp | negative baseline |
| C | +3.25pp | [−1.38,+7.75] | 2 | −23.0pp | **POSITIVE** |
| D | −8.63pp | [−13.13,−4.13] | 2 | −41.0pp | NEGATIVE |

C 的 CI 跨 0；筛选为正只基于预注册点估计规则，不是显著正效应。

## 4. 对手分层

| model | 7e39S | E1D7R4 | 9D6ER4 | 3EAAR1 |
|---|---:|---:|---:|---:|
| A | 54.0 | 51.5 | 70.5 | 61.5 |
| B | 22.75 | 19.0 | 41.5 | 20.5 |
| C | 79.5 | 74.5 | 47.5 | 49.0 |
| D | 63.5 | 76.0 | 43.0 | 20.5 |

C：

```text
vs 7e39  +25.5pp
vs E1D7  +23.0pp
vs 9D6   −23.0pp  (mirror)
vs 3EAA  −12.5pp
```

C 的优势高度集中在两个对手，并对镜像/3EAA 有 MATCHUP_RISK。  
不能把 C 的正向筛选解释为全局强模型。

## 5. 预算与资源

```text
qualification valid       64
qualification prebattle error 1（未产生 battle）
formal                  3,200
reserve used                1
new battle_start        3,265
global after            8,479 / 8,510
workers                     8（本机 12 核）
formal wall              1,365.3 s
CPU time / peak RSS      NOT_MEASURED
remote                   OFF
```

## 6. 限制

```text
fixed four-opponent panel
not independent meta panel
not global model ranking
model+deck combinations, not pure model ability
worker_id is planned shard; actual process id not recorded
no true paired initial state
```

worker 聚类：

```text
WORKER_CLUSTER = NOT_IDENTIFIABLE
```

## 7. 结论

C 满足预注册探索性 `SCREEN_POSITIVE`，且有明确 MATCHUP_RISK；  
需要全新独立确认数据，不能把本次 3,200 局当正式确认。

D 总体负向；B 为弱基线；A 为参考。  
不训练、不部署、不自动启动第二阶段。

## 8. 产物

```text
data/existing_model_screening_1/
  protocol.json
  tasks.json
  asset_manifest.json
  preflight.json
  qualification.json
  integrity_audit.json
  analysis.json
  batch_formal.json
  resource_usage.json
  run/budget.jsonl
  run/work/<game>/result.json
```
