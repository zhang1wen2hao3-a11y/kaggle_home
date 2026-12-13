# EXISTING MODEL COMPARABLE GROUPS

日期：2026-12-13  
来源：上一轮 165 files / 98 unique hash + 本轮选择表；未重新 forward

## 同卡组可比较组

### 26c6

```text
cand26c6M      9921a904…  deck eacc5270…
P6-T1-I01      4e731949…  deck eacc5270…
cand26c6S      path exists; hash in previous index
```

P6 与 Base 同 deck，适合“同卡组策略改进”比较；  
但 P6 原评估 +0.241pp CI 跨零，不作为已确认强模型。

### 0904

```text
cand0904R1     4b5036ae…  deck 74058148…
c0904R1        separate checkpoint; identity from previous index
```

### 9d6e

```text
cand9D6ER4     92593295…  deck 1a990556…
cand9D6S3C     path exists; identity from previous index
```

### f5f8

```text
candf5f8E      5cbdea4f…  deck e6dc1181…
candf5f8S      15a8e161…  same deck hash e6dc1181…
```

## 不同卡组组合

```text
7e39S   a461c5bc…
3EAAR1  4e26d986…
E1D7R4  3837ca47…
```

不同卡组组合的胜率必须保留 model+deck 身份；  
不能直接把组合胜率解释为纯模型能力。

## 未完成

```text
parameter count / architecture for all 98 — NOT_RELOADED
legacy model dirs with missing model.pt — MISSING
```

机器可读：

```text
data/historical_model_ranking_1/model_groups.json
```
