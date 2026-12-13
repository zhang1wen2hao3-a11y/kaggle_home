# MODEL REEVALUATION SHORTLIST

日期：2026-12-13  
状态：**1 candidate / not a strength ranking**

## R1. PPO-DETACHED seed20261213-0009

```text
checkpoint
data/eval_r1_4/formal1/multiseed1_local/seed20261213/txn1/seed20261213-0009_after.pt

SHA256
b705a1abe82609daed634d184fa1358d032a24bd8f318295ac185418fe581efa
```

### 为什么值得

- 原评估 deterministic point +1.31pp，但 CI 建立在未验证的 paired 构造上；
- 3 个 seed 中固定选择**第一个预注册 seed**，不是选最高分；
- 资产存在，可作为 NormalAgent 适配器加载；
- 重新评估可以直接检验“独立样本下是否仍有正效应”。

### 原评估哪里不可靠

```text
PAIRING_INVALID
Engine initial state not matched
paired CI cannot be used
```

### 正向/负向证据

```text
positive: +1.31pp point (paired, invalid CI)
negative: stochastic −5.69pp; fixed diagnostic Panel; no independent confirmation
```

### 新评估能解决

```text
独立游戏下 deterministic candidate − Base 的点估计与 CI
```

不能解决 seed 总体/泛化。

### 运行

```text
adapter: NormalAgent
KT01: no
SearchBegin: no
V1: within scope if checkpoint converted to agent dir
```

### 成本

```text
1,600 independent games per arm? draft only
actual execution requires new authorization
```

### 停止

```text
if independent CI upper <=0 or point <+1pp: close this candidate
if CI lower >=+3pp: escalate to confirmatory design, not deploy
```

## 未入选

```text
seed20261214/15 — highly similar, would invite seed shopping
PPO-FORMAL iter10 — no positive evidence
P6 — no +3pp; evaluation lifecycle gap
KT01 — R3 not authorized
REP3_R1_D — hash equals Base
```

本名单不代表模型战力排名。
