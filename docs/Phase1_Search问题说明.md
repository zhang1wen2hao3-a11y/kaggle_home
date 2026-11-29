# Phase 1 Attack-Cycle Search：本地 live engine 问题说明

**日期**：2026-11-30  
**范围**：26c6 Slowking Phase 1 诊断，Attack-Cycle Search  
**结论**：本地 `cg.game` 不能在 live battle 中安全调用 Search API；Search 三列暂标 `NEEDS_SEARCH`。

---

## 1. 目标

Phase 1 想判断：

- 当前 Slowking 状态是否存在合法攻击路径；
- 如果没有，是资源/顶牌问题，还是模型没发现。

计划用 `search_begin_input` + `search_step_raw` 做短深度搜索：

1. 从 live obs 开始；
2. 枚举合法动作；
3. 检查是否到达一个带合法攻击选项的状态；
4. 输出 `True / False / Unknown`。

---

## 2. 实际现象

只要在 live battle 中调用 Search API，之后 `battle_select` 会报：

```text
File ".../cg/game.py", line 69, in battle_select
    raise IndexError()
IndexError
```

出错前最后一条 select 是：

```text
turn 16, seat 1
select = {
  "type": 0,
  "context": 7,
  "minCount": 1,
  "maxCount": 1,
  "remainDamageCounter": 0,
  "remainEnergyCost": 0,
  "option": [],
  "deck": None,
  "contextCard": None,
  "effect": None
}
act = []
battle_select([]) -> IndexError
```

注意：

- `minCount=1`；
- `option=[]`；
- 没有任何合法动作可选。

这不是正常的可决策状态。

---

## 3. 复现路径

### 3.1 同进程 sidecar probe

`dev/probe_attack_live2.py`

- 在 `battle_select` 前调用 `search_begin_raw` / `search_step_raw`；
- 前 3 次 probe 成功返回 `False`；
- 之后 `battle_select` IndexError。

### 3.2 先提交动作、再 probe 旧状态

`dev/probe_attack_live3.py`

- 先 `battle_select`，再 probe 保存的旧 obs；
- 仍然在后续 `battle_select` IndexError。

### 3.3 fork 子进程隔离

`dev/probe_attack_live4.py`

- `os.fork()` 子进程做 search，父进程继续 battle；
- 5 次 probe 都返回 `False`；
- 父进程仍在后续 `battle_select` IndexError。

### 3.4 放进 SearchAgent 正常搜索循环

`dev/smoke_search_attack.py`

- 使用 `SearchAgent(cfg=SearchCfg(...))`；
- 在 `_rollout` 里记录 `attack_seen`；
- 同样在 turn 16 遇到 `option=[] / minCount=1`；
- `battle_select([])` IndexError。

### 3.5 调试日志

`dev/debug_search_battle.py` 完整打印了动作：

```text
me 1 turn 16 n 0 minmax 1 1 act [] s []
FAIL IndexError
```

---

## 4. 判断

不是动作 sanitize 问题，也不是 fork 隔离问题。

更像是：

- Search API 与 live `Battle` 共享同一引擎全局状态；
- `SearchBegin` / `SearchStep` / `SearchEnd` 改变了 live battle 的内部状态；
- 之后引擎返回一个 `minCount=1` 但 `option=[]` 的非法 select；
- 继续 `battle_select` 必然失败。

也就是说：

> **本地 `cg.game` 的 Search API 不能和 live battle 交错使用。**

---

## 5. 影响

不能从本地 live 游戏生成可靠的 Attack-Cycle Search 标签。

因此 Phase 1 表中：

- 搜索确认无攻击路径
- Search Unknown
- 依赖隐藏信息的攻击路径

这三列必须保持 `NEEDS_SEARCH`，不能用污染数据硬填。

已完成的 replay 可观测指标不受影响：

- 攻击可达率；
- Prep 机会；
- Prep 执行率；
- Prep→攻击转化；
- 连续攻击率；
- Prize/Slowking。

---

## 6. 可选方案

### A. 在 Kaggle 官方 runner 做 Search

Search API 可能只在官方 runner/独立引擎实例中正常工作。  
可提交一个只记录 `search_begin_input` 与探测结果的 probe agent。

### B. 独立引擎进程 + 状态传输

需要：

- 在独立进程启动干净 engine；
- 把 live obs / search_begin_input / deck arrays 传进去；
- 探测完不影响主 battle；
- 但当前 `fork` 失败，需要真正进程级隔离或 snapshot/restore。

### C. 放弃 Search，先做 Observable Prep Attribution

不依赖 Search，先利用：

- `prep_missed_prev`（18–23%）；
- Prep 执行率；
- Prep→攻击转化。

先做 `V_prep` 辅助监督，等有可靠 oracle 再考虑 DAgger。

---

## 7. 一句话结论

**本地 Search API 会在 live battle 中产生 `option=[] / minCount=1` 的非法状态并导致 `battle_select` IndexError；因此不能本地 live 生成 Attack-Cycle Search 标签。Search 三列暂标 NEEDS_SEARCH，先转在线 runner 或 Observable Prep 监督。**
