# HISTORICAL EVAL CODE LINEAGE

日期：2026-12-13  
状态：**CURRENT_SOURCE_ONLY**

## 1. 可用证据

```text
git log for audited files       NO_COMMITS
historical packaged source      NOT_FOUND for most evaluations
manifest/source snapshots       partial
current source hashes           available
```

审计文件：

```text
dev/ppo3_runner.py
dev/mixed2_collect_worker.py
dev/nextgen1a_run.py
dev/nextgen1b_collect.py
build/port_plain/ptcg/rl/search_agent.py
build/port_plain/ptcg/tracker.py
dev/eval_infra/contracts.py
```

当前 hash：

```text
ppo3_runner.py
mixed2_collect_worker.py
nextgen1a_run.py
nextgen1b_collect.py
search_agent.py
tracker.py
contracts.py = d250aabde50648ef60c6821214c175e21b5a9d303f67caa28196af32e528e82f
```

见 `data/historical_eval_reliability_1/code_lineage.json`。

## 2. 关键代码事实

### 2.1 `mixed2_collect_worker.Opp`

```python
class Opp:
    def __init__(self, base):
        self.sa = SearchAgent(...)
        self.deck = list(self.sa.deck)
    def deck_request(self):
        return list(self.deck)
    def act(self, obs):
        return self.sa.agent(obs)
```

`deck_request` 不重置 `InfoTracker`。  
`SearchAgent.agent` 的新局重置依赖 `select is None`；正常首决策不保证触发。

### 2.2 `nextgen1a_run.py`

```python
opps = {o: Opp(...) for o in OPP}
```

该字典在 128 局间复用，因此 E04 使用同一问题路径。

### 2.3 `nextgen1b_collect.py`

```python
op = Opp(...)  # created per task
```

每任务独立构造，未发现 worker 内跨局复用。

### 2.4 `remote_eval_worker.py`

每局 `R.Opp()`，`deck_request` 走 `select=None` 分支，未发现确认的同一泄漏路径。

### 2.5 `sm2u_run.py`

```python
_W["opp"] = {o: Opp(...) for o in OPP}
```

跨局复用；E07 已确认失效。  
`sm2u_r2_run.py` 改用 `ResetOpp`，但 E08 因 debug 64>32 预算违规。

## 3. 谱系结论

```text
E04/E07 → CONFIRMED leaked source path
E08    → confirmed budget stop, state reset patched
E01/E02/E05/E10 → no confirmed shared Opp leak in audited source
E03/E11/E12 → historical source version unverified
```

不能把当前源码存在缺陷直接外推到所有历史版本；  
也不能因当前已修复就认定历史安全。

## 4. 状态

```text
EXACT_EXECUTED_SOURCE_VERIFIED = 0
SOURCE_VERSION_PARTIALLY_VERIFIED = 2（E09/E10）
CURRENT_SOURCE_ONLY = 8
HISTORICAL_SOURCE_UNAVAILABLE = 2
```
