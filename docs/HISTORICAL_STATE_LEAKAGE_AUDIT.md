# HISTORICAL STATE LEAKAGE AUDIT

日期：2026-12-13  
最高优先级：跨局 Agent/Tracker 状态

## 1. 已确认

### E07 SM-KT01-2U-R1

```text
mixed2_collect_worker.Opp.deck_request() 只返回 deck
Worker 的 _W["opp"] 跨 4,800 局复用
TopSearchAgent/learner 有 reset；opponent 没有
```

结果：`CONFIRMED_STATE_LEAKAGE`。  
`seat=1` 2,397/2,397 全胜是执行污染证据之一。

### E04 NEXTGEN-1A

```text
nextgen1a_run.py
opps = {o: Opp(...)} 在 128 局外创建
play() 复用 opps[opp]
```

结果：`CONFIRMED_STATE_LEAKAGE`。  
1A 的 128 局不能作为无污染对手行为证据。

### E08 SM-KT01-2U-R2

`ResetOpp` 已加入并观测修复；但 debug 实际 64 > 授权 32，停止。  
`CONFIRMED_BUDGET_VIOLATION`，不是模型效果结果。

## 2. 未发现确认泄漏

| eval | 路径 | 证据 |
|---|---|---|
| E10 V1 qualification | ResetOpp 每局重置 | 48 局，0 错误 |
| E09 capability | ResetOpp 每局重置 | 136 局，0 错误 |
| E05 NEXTGEN-1B-A | 每 task 新建 Opp | 3,136 games |
| E01 PPO-FORMAL | 每局 R.Opp/worker 生命周期 | 当前 source only |
| E02 PPO-DETACHED | per-game runner | 当前 source only |

`NO_LEAKAGE_FOUND_IN_VERIFIED_PATH` 不等于历史执行版本已证明安全。

## 3. 未确认

```text
E03 P6-T1-I01
E11 BTI-1
E12 PPO-MIXED-2-PILOT
```

缺少可核验的执行源/生命周期证据：

```text
UNVERIFIED_HISTORICAL_PATH
```

## 4. 影响机制

已确认的残留状态包括：

```text
InfoTracker
top_ids/top_turn
known hand
serial/history caches
forced_run/attack_seen
```

未确认其实际 encoder 输入影响大小的精确数值；  
不能凭代码缺陷直接改写历史胜率。

## 5. 最早版本

Git 对审计文件无提交历史：

```text
EARLIEST_VERIFIED_VERSION = R1 / NEXTGEN-1A source snapshot (current files)
EARLIEST_VERIFIED_DATE = 2026-12-13
EXACT_HISTORICAL_EPOCH = UNKNOWN
```

## 6. 结论

```text
CONFIRMED_STATE_LEAKAGE_SCOPE = E04, E07
CONFIRMED_BUDGET_DEFECT_SCOPE = E08
UNVERIFIED_SCOPE = E03, E11, E12
```
