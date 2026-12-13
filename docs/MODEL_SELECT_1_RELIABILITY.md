# MODEL-SELECT-1 RELIABILITY

日期：2026-12-13  
结论：**EXECUTION VALID / RANKING DESCRIPTIVE ONLY**

## 资产

```text
manifest       data/eval_r1_4/formal1/calibration/manifest.json
results        data/eval_r1_4/formal1/calibration/results.json
matrix         data/eval_r1_4/formal1/calibration/matrix.json
ledger         data/eval_r1_4/formal1/calibration/ledger.jsonl
runner         dev/cal_worker.py
```

模型/deck hash 均来自 manifest；不是当前目录推断。

## 执行

```text
games 1,500
invalid 0
cells 15 ×100
seat 750/750
first_player 0: 1500/1500
```

`cal_worker.py`：

```text
每个 task 新建 learner SearchAgent
每个 task 新建 Opp
```

因此：

```text
STATE_ISOLATION = NO_SHARED_OPP
EXECUTION_INTEGRITY = PASS
```

不是 `mixed2_collect_worker.Opp` 的共享实例路径。

## 统计

15 个 cell 的实际分数：

```text
26c6: 22,24,26,27,32
0904: 42,45,46,63,65
9D6:  31,38,42,77,82
```

历史报告一致。  
但这些是 **model + deck + opponent** 的组合结果。  
`first_player` 全部为 0，seat 与 first 完全混杂；不能把 seat 差异解释为纯 first-player 效应。

## 裁决

```text
EXECUTION_INTEGRITY = PASS
STATE_ISOLATION = PASS (new Opp per task)
MODEL_IDENTITY = PASS
DECK_IDENTITY = PASS
SEAT_CONTROL = BALANCED
FIRST_CONTROL = NOT_CONTROLLED
STATISTICAL_VALIDITY = DESCRIPTIVE_ONLY
RANKING_RELIABILITY = C_UNVERIFIED_FOR_PURE_MODEL
```

## 对 cand0904 的 PPO 基础选择

在该 15-cell 面板中，cand0904 对强对手 42–46%，对 9D6/3EAA 63–65%；
cand26c6M 22–32%；cand9D6 31–82%。

因此：

```text
cand0904 作为控制/PPO 基础的选择仍有该面板内的描述性支持
不能证明它是全局最强模型
```

不是“已证明 cand0904 > 9D6”或反之。

## 限制

```text
n=100/cell
first fixed 0
deck/opponent confounded
no per-game raw in 255-cell table
```

机器可读：

```text
data/historical_model_ranking_1/model_select_audit.json
```
