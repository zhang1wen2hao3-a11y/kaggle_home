# EXISTING-MODEL-SCREENING-1 QUALIFICATION

日期：2026-12-13  
状态：**PASS_64_VALID / ONE PRE-BATTLE RETRY**

## 结果

```text
planned qualification      64
unique records             65
valid completed            64
pre-battle errors           1
first mismatches            0
cells                       64
seat 0 / seat 1            32 / 32
```

## 覆盖

```text
4 models × 4 opponents × 4 seat×first cells
每个 cell 1 局
```

## 预检

`data/existing_model_screening_1/preflight.json`：全部 checks PASS。  
模型/deck hash 与 G0 指定值一致。

## 首个真实局

```text
qual-A-0-01
seat 0 / planned first 1 / actual first 1
result winner index 1
learner 107 actions
wall 2.37s
COMPLETED
```

## 首个失败说明

`qual-A-0-00` 在创建游戏目录时命中已存在目录，未进入 battle，未产生结果。  
修复后将 `qual-repl-A-0-00` 作为 reserve 补测；64 个有效 qualification 覆盖完整四格。  
保留失败记录，不删除、不退款。

## 隔离

每个真实任务：

```text
new learner Agent
new opponent Agent
GameSession.start: learner_reset=1, opponent_reset=1
actual first == planned first
```

## 裁决

```text
QUALIFICATION = PASS
FORMAL_ALLOWED = true
```
