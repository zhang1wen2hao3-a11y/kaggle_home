# MODEL REEVALUATION PROTOCOL DRAFT

日期：2026-12-13  
状态：**DRAFT / NOT AUTHORIZED**

## 候选

```text
1 candidate
PPO-DETACHED seed20261213-0009
```

## 阶段

### Stage 0 运行适配

- 把 after.pt 转为标准 agent dir；
- 校验 hash 与报告身份差异；
- NormalAgent / R.one 兼容；
- 不改模型权重/策略。

### Stage 1 筛选

- 4 对手 × 4 seat/first cells；
- 每格 10 局/arm（160 per arm，320 total）；
- 仅筛掉明显运行错误；不以最高胜率选择。

### Stage 2 独立确认

- 4 对手 × 4 cells × 100 局/arm = 1,600 per arm；3,200 total；
- 独立游戏，unpaired；
- Base = 与候选同卡组的固定 reference；
- cell-equal score；
- game-level bootstrap 10,000；
- 冻结 +3pp 目标、CI 规则、停止规则。

## 预估

```text
3,200 independent games
local 16 workers: ~minutes to <1h
no training
no SearchBegin
```

## 停止

```text
point < +1pp and CI upper <=0 → close candidate
CI lower >=+3pp → confirmatory multi-panel design
else → INCONCLUSIVE, no automatic continuation
```

## 选择偏差

只预注册 seed20261213，不选三个 seed 的最好结果。  
不把筛选阶段胜率当正式收益。

## 资格

新评估必须重新走 preflight、独占目录、V1 适用检查；  
候选若需要转换/额外特征，不在原 V1 范围内，需单独运行资格。

不自动执行。
