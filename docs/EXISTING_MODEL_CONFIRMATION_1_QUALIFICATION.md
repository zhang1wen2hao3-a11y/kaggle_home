# EXISTING-MODEL-CONFIRMATION-1 QUALIFICATION

日期：2026-12-14  
状态：**PASS**

## 结果

```text
planned                 64
valid                   64
errors                   0
first mismatch           0
seat mismatch            0
cells                   32
processes                9
```

每个 `arm × opponent × seat/first` 格 2 局；覆盖 A/C 两臂。

## 实际证据

```text
每局新建 learner/Opp
GameSession reset evidence both = 1
actual seat == planned seat
actual first == planned first
model_control = MODEL_CONTROLLED
```

首局：

```text
conf-qual-A-0-00-0
PID 234044
worker_instance_id 234044:7361841
worker_execution_order 1
wall 1.521s
cpu_user 2.385s
maxrss 624436 KB
```

## 预检

`preflight.json` 全部 PASS；manifest 8,064 tasks（64 canary + 8,000 formal）。  
后续正式 manifest 仍固定 8,000。

## 裁决

```text
QUALIFICATION = PASS
FORMAL_ALLOWED = true
```

资格数据不进入确认统计。
