# EXISTING MODEL UTILIZATION AUDIT

日期：2026-12-13  
状态：**STATIC AUDIT / NO GAMES / NO OPTIMIZER / REMOTE OFF**

## 0. 最终裁决

```text
DUPLICATES_CLOSED_ROUTE
```

现有模型选择/路由/专精路线已经真实尝试过；没有发现与历史路线具有实质区别、且仅靠现有数据即可支持的新方法。  
不启动新实验、不训练、不评估、不部署。

## 1. 历史方法盘点

| 方法 | 是否存在 | 是否真实执行 | 正式实战证据 | 结论 |
|---|---|---|---|---|
| 15×17 卡组对位选择表 | 是 | 是，生成训练 banks / testset | 255 cells；131 init / 124 non-init / 41 unique | **对手专项表，不是全局强度排名** |
| Mixed League | 是 | 是，训练对手池 | 无独立模型选择 A/B | 训练机制，不是推理集成 |
| 按己方卡组选模型 | `choice-self` 表存在 | 用于训练/评测表 | 仅 f5f8 行有强证据 | 静态选择，历史已覆盖 |
| 按对手卡组选模型 | 15×17 表 | 用于 banks/testset | 对局前对手 deck 不可知 | 部署信息边界不合法 |
| 运行时 router（复合包） | `router_main.py` 等 | 是，50 局 | cov .70/m .10: 24/50 触发，96% 首次命中 | 没有 ≥5pp 专家，路由不触发 |
| 模型集成/权重平均 | 个别实验 | 未形成正式路线 | 无本仓库正式结果 | 无互补性证据 |
| 模型替换/覆盖 | `build_from_master` | 是 | 格级 5pp / n≥400；行级 1pp | 有严格规则，不是模型排名 |

## 2. 15×17 表如何生成

规则写死在：

```text
tools/build_from_master.py
THRESH_CELL=5.0
THRESH_ROW=1.0
VERIFIED_N=400
```

- 母表唯一证据源；交付表由母表重算，禁止手改。
- 格级替换：候选对 init 胜率 ≥5pp 且 n≥400。
- 行级替换：场权重加权得分 ≥1pp。
- 镜像格：内战最强驾驶员，矩阵记 0.5。
- 表键是 `(我方卡组, 对手卡组, 我方驾驶员, 对手驾驶员)`，不是 `(模型)`。

因此：

```text
15×17 出现频率 ≠ 模型强度
不同格胜率不能合并成统一排名
```

## 3. 已有互补性证据

### 决赛圈 H2H

```text
candf5f8S 对四个候选 64–75%，第一梯队无短板
cand7e39S 平均 63.9%，但打不过 f5f8S
cand26c6M 平均 28.6%
cand26c6S 25.1%
r1A 34.2%
```

这是**卡组克制**，不是模型互补。

### 同牌同对手的真实收益

```text
f5f8   +10.5pp（主要来自 shuppet 格；两格退步）
26c6   +1.7pp（统一方案 A 后）
7e39   +0.1pp（训练白做）
2617   −2.8pp
e1d7   +1.3pp
9d6e   +2.1pp
```

只有 f5f8 行有强正证据；其余不足以支持“模型库互补”。

### 15×17 inventory

```text
cells 255
init 131
non-init 124
unique non-init models 41
existing agent dirs 39
p3_c2_SWA weights/logs exist but build/agents dir missing; r1A missing
```

高频 specialist 出现次数不能当强度。

## 4. 运行时路由已试过

```text
tools/router_main.py
tools/make_sub_router.sh
tools/measure_classifier.py
tools/measure_first_hit.py
```

实测（50 局）：

| 阈值 | 触发 | 首次命中精确率 | 中位回合 |
|---|---:|---:|---:|
| cov≥.80/m≥.15 | 14/50 | 100% | 2 |
| cov≥.70/m≥.10 | 24/50 | 96% | 2 |
| cov≥.60/m≥.08 | 40/50 | 98% | 3 |

但识别率低：

```text
slowking 23%
abra 12%
```

且按“单格 ≥5pp + 覆盖率增益”规则：

```text
今天没有一个组合达标
```

所以 router 不是没实现，而是**没有值得接入的专家**。

## 5. 部署信息边界

| 信息 | 对局开始时是否合法可知 | 可用于选择 |
|---|---|---|
| 我方卡组 | 是 | 可以 |
| 我方模型 | 是 | 可以 |
| 对手卡组身份 | 否，需从公开出牌推断 | 只能在揭示后 |
| 对手手牌/牌库/奖品 | 否 | 不可以 |
| 对手未来响应 | 否 | 不可以 |

因此：

```text
“按对手卡组选模型”在开局时不可靠
“按己方卡组选模型”合法，但历史 choice-self 已覆盖
```

不能在开局使用对手隐藏 deck 做路由。

## 6. 历史失败原因

1. 模型差异与卡组差异混杂；不能把 `model+deck` 结果当模型强度。
2. 15×17 表是对手专项，不是全局排序。
3. 单格 n<400 / 单 seed 噪声导致表覆盖；历史 r1A/ph3/g6 掉回 init 是门槛不足，不是数据丢失。
4. Router 的瓶颈是**专家覆盖率低**，不是切换速度（共享 tracker 0ms）。
5. 没有独立 holdout 的模型选择 A/B。
6. 没有模型集成的正式对照。

## 7. 是否有实质新方法

候选新方法：

```text
按己方 deck 静态选择最佳模型
按对手 deck 动态路由
模型集成/权重平均
互补性选择
```

逐项：

| 方法 | 历史是否已有 | 新区别 | 结论 |
|---|---|---|---|
| 按己方 deck 静态选择 | `choice-self` 已有 | 无 | DUPLICATE |
| 按对手 deck 动态路由 | router 已有 | 无；且开局隐藏 | DUPLICATE + INFO_BOUNDARY |
| 模型集成 | 个别实验/外部参考 | 无本仓库正式证据 | NOT_ESTABLISHED |
| 互补性选择 | 15×17 表/H2H | 只有卡组克制证据 | INSUFFICIENT |

没有发现“新信息、新监督、新安全边界”级差异。

## 8. 仅靠现有数据能否判断价值

可以判断：

```text
只有 f5f8 行有强正收益
router 无达标专家
15×17 不能做全局排序
对手 deck 开局不可知
```

因此：

```text
靠现有数据不足以支持新的模型选择/路由实验
```

需要新的独立 holdout、合法开局信息或真正互补的专家，才可能改变结论。

## 9. 最终状态

```text
EXISTING_MODEL_UTILIZATION = DUPLICATES_CLOSED_ROUTE
new games                  0
new continuation           0
new optimizer              0
remote                     OFF
PPO-3C                     NOT_STARTED
deployment                 HOLD
HOLD_RESEARCH              ACTIVE
```

不启动模型选择、路由、集成或替换实验。  
保留 15×17 表、driver registry、router 代码与历史证据，不删除。
