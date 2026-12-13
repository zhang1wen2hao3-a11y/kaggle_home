# EXISTING-MODEL-CONFIRMATION-1 PROTOCOL

日期：2026-12-14  
状态：**FROZEN BEFORE FORMAL RUN**

## 1. 目标

独立确认：

```text
C = cand9D6ER4 + 9d6e deck
A = cand0904R1 + 0904 deck
```

固定四对手、四 `seat × first` 格；仅确认固定面板下的重复性，不是全局 meta 评价。

## 2. 资产

| arm | model | SHA256 | deck SHA256 |
|---|---|---|---|
| A | cand0904R1 | 4b5036ae… | 74058148… |
| C | cand9D6ER4 | 92593295… | 1a990556… |

对手：

```text
7e39S / E1D7R4 / 9D6ER4 / 3EAAR1
```

C 对 9D6ER4 为镜像，保留；不删除弱对手。

## 3. 设计

```text
arms                         2
opponents                    4
seat × first cells           4
games/cell/arm             250
per arm                  4,000
total                    8,000
```

所有确认游戏全新；筛选 3,200 局不进入确认统计。

## 4. 预算

```text
qualification  64
formal       8000
reserve        32
total        8096
global before 8479
global cap   16575
```

## 5. 主要指标

固定四对手、四 cell 等权 draw-half score：

```text
win 1 / draw .5 / loss 0
Delta = C - A
```

独立分层 bootstrap，20,000 次，seed `20261222`。

## 6. 裁决

```text
CONFIRMED_POSITIVE_TARGET_MET
  CI lower > 0 and point >= +3pp

CONFIRMED_POSITIVE_BELOW_TARGET
  CI lower > 0 and point < +3pp

INCONCLUSIVE
  CI includes 0

CONFIRMED_NEGATIVE
  CI upper < 0
```

`TARGET_3PP_EXCLUDED` 仅在 CI upper < +3pp 时使用。

## 7. 风险

任一对手 `< A − 10pp`：

```text
MATCHUP_RISK = true
```

局部风险与总体裁决分开报告；不删对手、不改权重。

## 8. 运行

```text
real deployment argmax
no training
no SearchBegin
no extra policy override
actual worker PID/start identity/sequence recorded
```

## 9. 产物

```text
data/existing_model_confirmation_1/
  protocol.json
  tasks.json
  asset_manifest.json
  preflight.json
  power.json
  stats_fixture.json
  qualification.json
  integrity_audit.json
  analysis.json
  run/budget.jsonl
  run/work/<game>/result.json
```
