# EXISTING MODEL ASSET INVENTORY

日期：2026-12-13  
扫描：`build/agents/*/model.pt` + 4 个显式 checkpoint；未执行 forward

## 统计

```text
build/agents model.pt files   165
unique SHA256                 98
alias/duplicate files         67
extra checkpoints               4
```

## 已核对 checkpoint

| model | path | SHA256 | 状态 |
|---|---|---|---|
| cand26c6M | build/agents/cand26c6M/model.pt | `9921a9040b2352674501a07f8294d6189906a7b10b79d71dbfbcbd85c4d8a12b` | VERIFIED |
| cand0904R1 | build/agents/cand0904R1/model.pt | `4b5036ae8e96db4b09c8ccad0cf633b824c16bb0b2535a81d1227a49111c25f0` | VERIFIED |
| P6-T1-I01 | build/agents/P6-T1-I01/model.pt | `4e731949d3183b3464f65d64788a7c09ad9955375a3b5814eb36cfb635f2c493` | VERIFIED |
| REP3_R1_D | build/agents/REP3_R1_D/model.pt | `9921a904…`（与 Base 同 hash） | ALIAS_OF_BASE |
| PPO-FORMAL iter10 | data/eval_r1_4/formal1/run3/iter10_model.pt | `b469eb17…` | VERIFIED |
| KT01 | external/…/ir10c2_treatment_best.pt | `7e6ac2d8…` | VERIFIED, needs top adapter |
| DETACHED seed20261213 | …/seed20261213-0009_after.pt | `b705a1ab…` | PARTIAL（报告 hash 为 22f013…，不一致） |
| DETACHED seed20261214 | …/seed20261214-0010_after.pt | `b71c1657…` | PARTIAL |
| DETACHED seed20261215 | …/seed20261215-0008_after.pt | `4f25cd11…` | PARTIAL |

## 限制

```text
architecture metadata not loaded for all 165
parameter counts NOT_MEASURED
training integrity inherited from reports
duplicate hashes = aliases, not independent models
detached after.pt hashes do not match report model hashes
```

机器可读：

```text
data/historical_eval_reliability_1/model_inventory_raw.json
```

## 结论

现有资产数量充足，但**独立模型数不能按文件数计算**；98 个 unique hash。  
只有 PPO-FORMAL、P6、Base、cand0904R1、KT01 的显式身份较完整。  
Detached 三候选是部分可恢复资产，不能直接当作已部署 agent。
