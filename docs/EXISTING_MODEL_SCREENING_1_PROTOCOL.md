# EXISTING-MODEL-SCREENING-1 PROTOCOL

日期：2026-12-13  
状态：**FROZEN BEFORE FORMAL RUN**

## 1. 目标

固定模型、固定卡组、固定四对手面板下，探索性筛选现有模型+卡组组合；不是训练方法验证，不是纯模型排名，不是正式非劣效性评价。

## 2. 资产

| key | model | model SHA256 | deck SHA256 |
|---|---|---|---|
| A | cand0904R1 | 4b5036ae… | 74058148… |
| B | cand26c6M | 9921a904… | eacc5270… |
| C | cand9D6ER4 | 92593295… | 1a990556… |
| D | candf5f8E | 5cbdea4f… | e6dc1181… |

对手：

| opponent | model SHA256 | deck SHA256 |
|---|---|---|
| cand7e39S | a461c5bc… | 7f6427f3… |
| candE1D7R4 | 3837ca47… | 03d0b231… |
| cand9D6ER4 | 92593295… | 1a990556… |
| cand3EAAR1 | 4e26d986… | 6ed3f32c… |

`cand9D6ER4` 对自身为镜像对阵；保留并标记。

## 3. 设计

```text
models                 4
opponents              4
seat × first cells     4
games per cell        50
formal games       3,200
per model            800
per model-opponent   200
per model-cell       200
```

独立游戏；不声明初始状态配对；不以 paired bootstrap 进行主要推断。

## 4. 预算

```text
qualification  64
formal       3200
reserve        32
total        3296
global baseline 5214
global cap      8510
```

所有 START 计入；不退款。

## 5. 指标

主要：固定四对手、四 cell 等权 draw-half score。  
次要：原始胜率、draw、按对手、seat、first、四格；invalid 单列并做最不利敏感性。

## 6. 探索性规则

```text
SCREEN_POSITIVE:
  candidate − A >= +3pp
  >=2 opponent strata positive
  all integrity checks pass

SCREEN_AMBIGUOUS:
  positive but <+3pp, or concentrated advantage

SCREEN_NEGATIVE:
  point estimate <= 0

MATCHUP_RISK:
  any opponent stratum < A − 10pp
```

不事后调整阈值。

## 7. 停止

```text
qualification error
actual first != planned
seat1 all-win extreme
budget/ledger failure
```

## 8. 文件

```text
data/existing_model_screening_1/
  protocol.json
  tasks.json
  asset_manifest.json
  preflight.json
  run/budget.jsonl
  run/work/<game_id>/result.json
  qualification.json
  analysis.json
```
