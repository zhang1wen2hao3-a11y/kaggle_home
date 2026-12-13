# PTCG AI Battle Challenge 实验工程

Kaggle 比赛 [The Pokémon Company - PTCG AI Battle Challenge Playground](https://www.kaggle.com/competitions/the-pokemon-company-ptcg-ai-battle-challenge-playground)
的智能体开发工程。队伍 `zhang1wen2hao3`。

| 项 | 值 |
|---|---|
| **任务** | 写一个 agent 打宝可梦集换式卡牌，最大化三局两胜（Bo3）胜率 |
| **提交形式** | `.tar.gz`（`main.py` + `deck.csv` + `cg/` + 权重），`-f` 上传、必须带 `-m` |
| **指标** | `cabt_bo3`（Elo 式，**会漂，见下文**） |
| **截止** | 2027-01-08 |
| **限制** | 每天 5 次提交，**总共 2 个计分位**（最近两份在池子里被拉去配对） |
| **队分** | **1082.1**（`57871935` `ptcg_sub_g6_db04` = db04 卡组 + PPO 训练权重）；另一臂 port@db04 1028.2 |

> **提交策略（用户定，2026-11-19）：两个计分位全部当探针，不留锚。**
> 原文："不需要守的那格，一开始分数高没什么用，就怎么能方便我们训练就怎么提交就行。"
> 依据：同一份提交读数一天内摆动 ±250 分（`LB记录.md` 被这条规律修正过三次）。
> 因此**任何跨时刻的 LB 差值一律作废**，只在"同一快照、同一状态"下读。

## ⚠️ 数据授权

`data/`、`cg/`、`deck.csv` 是比赛方数据（引擎 + 卡牌库），**已在 `.gitignore` 中排除**。首次使用：

```bash
bash fetch_data.sh
```

## PPO-MIXED-2-PILOT 工程验收（2026-12-12）

```text
four-cell real smoke: PASS (5 games)
local KL full-distribution: PASS fixture
segmented rollback: PASS fixture
train_logs empty rejection + write: PASS
ledger concurrency: PASS
DETACHED_CRITIC shared grad: 0
Pilot real training/eval: NOT STARTED
```

报告：`docs/PPO_MIXED_2_PILOT_engineering_report.md`

## PPO-MIXED-2-PILOT 阻塞（2026-12-12）

```text
status STOPPED_BEFORE_PILOT
new games 0 / 3216
cause engine seat/first-player four-cell control unavailable
```

`battle_start` 的 deck0 固定先手；`reverse_player` 只允许第二玩家选择先后手，不能实现 learner seat0 后手或 seat1 先手。  
未启动训练/评估。报告：`docs/PPO_MIXED_2_PILOT_blocker.md`

## PPO-MIXED-2-PREP（2026-12-12）

```text
DETACHED_CRITIC fixture: initial logits/value identical
critic detached shared-trunk grad: 0
critic value-head grad: nonzero
multi-batch conflict: 1/4 negative (cos -0.314, +0.353, +0.147, +0.174)
first-player/seat independent control: NOT IMPLEMENTED
local KL early stopping: NOT IMPLEMENTED
```

报告：`docs/PPO_MIXED_2_PREP_report.md`

## PPO-MECHANISM-1（2026-12-12）

```text
multi-opponent diagnostic: external pool effect -0.6025pp, CI [-4.0059, +2.8012]
training opponent effect: -3.5333pp
Actor/Critic shared-trunk gradient cosine: -0.3139
training/eval policy: stochastic sampling
deployment policy: temp=0 argmax
first-player: all 0 under reverse=False
```

结论：当前固定/多对手 PPO 均未建立稳定正收益；下一阶段优先研究多对手 + critic 梯度隔离 + policy/deployment 一致性。
报告：`docs/PPO_MECHANISM_1_report.md`

## PPO-NEXT-1-DIAG-V2 结果（2026-12-12）

```text
candidate        iter7_train.pt (7 accepted rounds)
pairs            3000
games            6000
training external pool effect  -0.6025 pp
95% CI                         [-4.0059, +2.8012] pp
training opponent effect       -3.5333 pp
invalid games                  1 / 6000
```

结论：没有建立跨对手池正收益；单对手专项也为负。以后默认研究多对手/泛化，不再以单一固定对手为默认训练目标。

- `docs/PPO_NEXT_1_DIAG_V2_final_report.md`
- `docs/PPO_NEXT_1_guard_diagnosis.md`

## PPO-FORMAL-1 正式结题（2026-12-12）

```text
accepted PPO iterations   10
optimizer steps           662 / 700
candidate                 run3/iter10_model.pt
candidate score           0.21500
base score                0.21727
effect                    -0.227 pp
95% CI                    [-2.682, +2.205] pp
POSITIVE_EFFECT           NOT_ESTABLISHED
TARGET_3PP                NOT_SUPPORTED
deployment                HOLD
PPO-3C                    NOT STARTED
```

详细报告：

- `docs/PPO_FORMAL_1_final_report.md`
- `docs/PPO_FORMAL_1_exception_reconciliation.md`
- `docs/PPO_FORMAL_1_mechanism_analysis.md`
- `docs/PPO_FORMAL_1_research_reset_IV.md`
- `docs/MODEL_SELECT_1_preparation.md`
- `docs/MODEL_SELECT_1_calibration_report.md`
- `docs/PPO_NEXT_1_registration.md`
- `docs/PPO_NEXT_1_guard_diagnosis.md`

## 当前状态（TL;DR）

**agent = 神经策略（4.55M 参数 PPO）+ 卡组。规则 greedy 只作为对照与兜底。**

| 项 | 值 |
|---|---|
| 队分 | **1082.1**（G6 = db04 卡组 + 训练权重） |
| 面板读数 | 全格最高 `cand9D6ER4` **72.2%**（靠 7e39 格 88% 拉高）；剔除 7e39 后 `cand0904R1` **61.8%** 最高 |
| 已确认的真收益 | ① 训练配方本身（G4-B 0.5337 [0.5093,0.5581] vs port，首次显著）② **每个训练块做 SWA** ③ db04 换牌（+53.9 队分） |
| 已归零的方向 | 对位特化（specialist）4 条线全零 · 奖励塑形 S0–S4 · 开局 BC · 蒸馏 D1 · 决策重排 · LR/批次/调度 A2–A4 · 跨 run 权重平均 |
| 唯一未闭环线索 | **KL 锚 0.005 + 块内 SWA**（单种子单格领先，摆幅 13.3→4.7pp，待 3 种子×17 格） |
| 当前方案 | **进化式选育循环（evo loop）**：4 族 × 4M 步 → 20 候选 → bank 闸门 +1.5pp → 选 4 晋级，最多 5 轮 / 80M 步；KL 锚追"最新的自己"（见文末专节） |

### v2 面板读数（17 格 × 150 局 / 种子，`logs/meta/<cand>_v2_s950000/`）

| 驾驶员 | 卡组 | 全格加权 | 剔除 7e39 | 格子数 |
|---|---|---:|---:|---:|
| `cand9D6ER4` | dunsparce_abra | **72.2%** | 58.6% | 17 |
| `cand0904R1` | dreepy_drakloak | 53.2% | **61.8%** | 17 |
| `cand3EAAR1` | dreepy_drakloak | 45.5% | 50.1% | 17 |
| `candE1D7R4` | z_ogerpon_toolbox_miwa | 42.1% | 37.9% | 17 |
| `lrsweep_a2_*_SWA` | e1d7 | 43.3% | — | 17 |
| `cand9D6E_SWA4` | dunsparce_abra | 78.1% | 56.7% | **2（不完整，不可比）** |

> ⚠️ **7e39 格单独读**：那是卡组结构问题（同驾驶员的端口版本也只有 35~41%，
> 9d6e/2617/f5f8 打它 60~89%），而且**我们的 7e39 比真人强**（真人天梯胜率 33%），
> 面板在这一格会过度惩罚我们 ⇒ 排强度看"剔除 7e39"列（与 LB 的 Spearman = +1.00）。

## 我们的 agent 现在是什么

三层，全部在 `port_repo/`：

| 层 | 位置 | 说明 |
|---|---|---|
| 引擎 | `cg/`（比赛方 `libcg.so`）+ `tools/` ctypes 封装 | 官方 C++ 引擎，`libcg.so` 用 `std::random_device`，不可播种 |
| 环境 | `port_repo/native/ptcg/`（C） | 观测/编码/追踪/卡组池全部重写成 C，与 Python 版逐位一致（`make -C native parity`） |
| 模型 + 训练 | `port_repo/native/model/`（CUDA）+ `src/`（PufferLib `c5d3c63` + 本地补丁） | **训练循环里没有 PyTorch** |

### 模型规格

| 项 | 值 |
|---|---|
| 参数量 | 4.55 M |
| 结构 | `PT_D=256`、`PT_H=8`、`PT_FFN=512`、`PT_LAYERS=4`、horizon 64 |
| 权重格式 | `.bin` = `PT_PARAMS` 顺序的扁平 fp32，**18,205,408 B**（长度不对就是坏文件） |
| 转换 | `PYTHONPATH=build/port_plain:. ./tools/py tools/native_weights.py import\|export` |
| 训练驱动 | `port_repo/native/train_native.py`，常用入口 `tools/db04_line.sh` |

### 训练循环的关键机制（都是踩坑换来的）

- **league / 冻结 bank**：`BANKS` 里的 `.bin` 作为冻结对手，`frozen_bank_pct = LEAGUE_PCT`，
  每个 bank 拿 `floor(agents×pct)` 个 env；约束 `league_pct × n_banks ≤ 1`，`PT_MAX_BANKS=16`。
- **加权靠重复**：想让某个对手占 40% 权重，就是把它在 `BANKS`/`SLOTS` 里重复写 4 次。
  没有"权重"参数，只有位置。
- **bank 的卡组**由 `BANKDECKS` 钉死；未标注的行是自博弈（`MIX_SELF`），其对手卡组从池里按
  `--deck-weights-file` 抽。
- **SWA**：每个训练块结束存快照 `experiments/native-<RUN>/<step:016d>.bin`，
  `tools/swa_avg.py` 做等权平均。这是目前**唯一可复现**的正收益旋钮，见下。

## 评估体系：判据先于实验

### 面板 v2（唯一的强度口径）

`decks/testset_meta_real_v2.tsv`：**17 格 × 150 局**，每格 = 一个"对手卡组 + 最强驾驶员"，
种子基 950000（逐局种子 950000/950002/…，所以**同种子可逐局配对**）。

```bash
# 本地跑一个候选的整张面板
bash tools/local_panel_v2.sh cand9D6ER4 6

# 配对检验（新候选 vs 对照，同种子逐局）
PYTHONPATH=build/port_plain:. ./tools/py tools/panel_paired.py --a cand9D6ER4 --b candE1D7R4 --tag v2

# 排名（自动剔除 7e39）
PYTHONPATH=build/port_plain:. ./tools/py tools/panel_rank.py --cands cand9D6ER4 cand0904R1 --tag v2
```

### 四条评估纪律（每条都付过代价）

1. **≥3 个种子（450 局配对）才能当真。** 单种子 150 局的"赢家"平均虚高 ~1.5σ。
   本项目的失败模式统一叫**胜者诅咒**：4 块里挑最好的一块，好块的好是噪声。
2. **"从 N 个候选里取最大"不是选拔，只是淘汰。** k=4 时最大值期望 `+1.6σ`，k=24 时 `+1.9σ`。
   扫描只能用来扔掉底部的，第一名必须独立大样本复测。
3. **头对头赢 ≠ 更强。** 非传递性是常态，任何改动都要看对统一基准的绝对胜率。
4. **面板有偏，LB 有漂**：面板过惩罚 7e39；LB 单次读数 ±250 分。
   任何"LB 涨了 X"必须同快照双读数，或改用回放统计。

## 分数地图（按卡组）

| 我方 | 最强对手卡组 | 缺口类型 | 证据 |
|---|---|---|---|
| 0904（dreepy） | 7e39 | 34.9% × 权重 56.7% = 优先级 #1 | 真人 n=11 |
| e1d7（ogerpon） | 7e39 | 34.9% × 46.5% = #2 | n=22 |
| 3eaa（dreepy） | 7e39 | 34.9% × 20.0% = #3 | n=6 |
| 9d6e（dunsparce） | — | 全格 72.2% 最高，但 7e39 格 88% 是主要来源；剔除后 58.6% | 面板 17 格 |

逐格缺口明细在 `docs/我方vs高分选手_逐格缺口_*.csv`、`docs/格子差距诊断_*.csv`。

## ✅ 有效（经过统计检验）

| 手段 | 效果 |
|---|---|
| **训练配方本身**（PPO + league + 真实野区卡组分布） | G4-B **0.5337 [0.5093,0.5581]** vs 端口权重（首次显著）；实盘队分 G6 1082.1 vs port@db04 1028.2（+53.9） |
| **每个训练块做 SWA** | 块间摆幅 **13.3pp → 4.7pp**；LR 扫描里 A2 配方 **36.4% → 43.3%**（CI [+1.3,+12.2]）；17th place 同法 +4.3pp |
| **换牌：db04** | 真实胜率 0.642 vs 7e39 0.568；队分 +53.9（同配方同 seed，只换牌） |
| 规则 greedy（`agents/greedy.py`） | 仍是零依赖兜底与对照基线，`main.py` 与其等价（0.510, n=300） |

## ❌ 已证伪（不要再试）

| 方向 | 结果 |
|---|---|
| **对位特化 p1/p2/p3/p4** | 权重位移仅 **0.0007%~0.0016%**（正常一轮 PPO 是 0.014%~0.05%），17 格 × 3 种子后**全部归零**；详见下节 |
| 奖励塑形 S0/S1/S2/S3B/S3C | λ=1 无效(+0.5pp)；奖品稠密奖励 **−8.6pp**（reward hacking）；PBRS 无优势(−4.2pp)；可攻击性进 Φ 无效 |
| 开局 BC（B1/B1b） | 前 3 回合冻结骨干微调，**改不动行为** |
| 蒸馏 D1（含 4M 版） | +1.4pp 在噪声内，目标格没保住 |
| 熵系数 S4 | 无收益 |
| 决策重排（branch probe） | **−6.8pp，z=−6.0** |
| LR / 批次 / 调度 A2–A4 | 14th 的配方（1e-5 + cosine + 4×batch）在本项目**一分不赚**；A2_SWA 3 种子 = **+0.0pp** |
| 跨 run 权重平均 | 无效（`tools/swa_avg.py` 仍在，但只用于块内） |
| 旧规则线的 MCTS / Q(s,a) / PIMC / 24 套卡组挑战 / rollout 旋钮 | 全部封死，见 `别再试.md`（30 项） |

## 对位特化（specialist）：为什么归零，以及唯一还活着的线索

**规格（用户定）**：先用 Bayesian 后验预测对手卡组，若 `P(最高) − P(当前) > 10%` 则切到该卡组
的对位最佳 agent；多个 agent 合并要求特攻胜率差 ≥5pp，否则用非特攻；主 agent 取
`覆盖率 × 胜率差` 最高的综合 agent。

**实测**（`docs/对位特化记录.csv`、`专项训练诊断_2026-11-27.md`）：

| 线 | 单种子/单格 | 3 种子 / 17 格 | 终判 |
|---|---|---|---|
| p1 0904→7e39 | +5.3pp (n=150) | +1.6pp（n.s.） | 零 |
| p2 e1d7→7e39 | +3.9pp，CI [−0.8,+8.6] | 3 种子 +3.1 / +0.6 / −2.8 → **+0.3pp** | 零 |
| p3 3eaa→7e39 | — | −1.6pp | 零 |
| p4 0904→7e39 + KL 锚 | raw 50.0/46.7/36.7/44.7（极差 13.3pp） | 未做 3 种子 | **未闭环** |

**根因（决定性证据）**：专项臂与起点的全局相对 L2 位移只有 **0.0007%~0.0016%**，
而历史上"能测出东西"的一轮是 0.014%~0.05% —— 位移小 10~70 倍。
`LR=2e-5` + 锚到起点 + 每块 500k 步 = **优化压力不足**，块间差异是采样噪声，不是策略震荡。
外部同赛道真实量级也只有 **+3~5pp/格**（Petit Canard 12 个 matchup specialist 平均 +3.5pp）；
拿 6th 的 +12~14pp 当目标是量级搞错（那是"切专家 vs 自己的泛用策略"，不是 specialist 训练收益）。

**唯一线索**：KL 锚 `KL_COEF=0.005` + 块内 SWA，四块 `48.7 / 44.0 / 47.3 / 48.0%`（baseline 43.3%），
摆幅压到 4.7pp、四块全在基线之上 —— **单种子、单格**，需要 3 种子 × 17 格才能判。
实现：`LOSS_ANCHOR_KL=7`（`port_repo/native/src/pufferlib.cu`），
`--kl-anchor-bin/--kl-anchor-coef`（`train_native.py`），`KL_ANCHOR=` 环境变量（`tools/db04_line.sh`）。

> **训练器层面的实现**：`LOSS_ANCHOR_KL=7` 用**采样 KL** `E[logπ_cur − logπ_ref]`（不是精确 KL），
> 锚 = 传入的 `--kl-anchor-bin`。**锚到哪由上层决定**：旧的对位特化脚本锚的是固定起点，
> evo loop 已改成**每块追最新自己（last-best 棘轮，`ANCHOR_SLACK_PP` 容差）**。
> 尚未做的是"精确 KL"（需要把锚的 logits 搬进 loss kernel）。

## 训练对手强度体检（`lgw` 口径，2026-11-27 用户规则）

> "如果 A 对战 bank B 的胜率高于 0.8 或者低于 0.1，都需要关注对手强度是否在线，
> 不符合的需要筛选掉，不能作为训练对手。"

| 胜率 | 含义 | 处理 |
|---|---|---|
| **> 0.8** | bank 是沙包，梯度信号"白捡" | 踢出训练对手，换更强的 bank |
| **0.1 ~ 0.8** | 健康 | 保留（`lgw` 落在 **0.4–0.7** 最好） |
| **< 0.1** | bank 太强，learner 拿不到可用梯度 | 踢出，或先降低对手强度再训 |

**离线体检**（训练前，独立工具）：

```bash
./tools/py tools/bank_audit.py \
    --agents cand9D6ER4 cand9D6E_SWA4 ab9d6e_r2A \
    --banks /root/league_g0003/bank_0.bin /root/league_g0003/bank_1.bin \
    --gpu root@connect.nmb2.seetacloud.com --n 450 --emit-ok
# 输出每个候选可用的 BANKS= 列表；有任何不合格 → 退出码 1
```

**在线体检**（训练中）：训练日志里 `lgw 0.456 [0:0.58/0.07 1:0.27/0.06 …]` 的方括号是**逐 bank
在线胜率**（`league_w_<b>/league_n_<b>`），evo loop 每轮训练完会把最后一段解析出来，
任何 bank 落出 (0.1, 0.8) 就告警，并在下一轮体检时剔除。

**在 evo loop 里的落地**：每轮训练前对「族首 × 每个 bank」各跑 450 局，
**逐族**生成可用 bank 列表（某个 bank 对某族太强/太弱就只对该族剔除），
再拿这份列表去跑该族的训练；如果一个都不剩，该族退化为自博弈 + 加权抽样并告警。

## 卡组资产

| 路径 | 内容 |
|---|---|
| `decks/pool_field/` | **196 套真实野区卡组**（60 个 archetype 名；**36 个名字只有 1 套**） |
| `decks/pool_final/` | **211 套**训练池 = 每 archetype ≤10 变种 + Kaggle 近邻补充（`tools/build_pool_final.py`） |
| `decks/weights_pool_final.txt` | 抽样权重（v3 格式）：一族内 champion **0.70** / 其余共 0.30；单套一族给 **1.0**；未列出的默认 1e-4 |
| `decks/testset_meta_real_v2.tsv` | 面板 v2 的 17 格 + 权重（强度口径的**唯一**定义） |
| `data/deck_corpus_local.csv` | 6258 局本地回放抽出的 342 套真实卡组（外部语料） |

> 卡组 id = `decks/pool_final` 下排序后的位置（`native/tools/export_tables.py <out> --pool decks/pool_final`）。
> 池子里 champion 是"字母序第一"，不是我们实际用的那套 —— 需要 `main=` 覆盖。

## 模型登记（model registry，2026-11-27）

### 强模型现在都在哪（散在四处）

| 位置 | 内容 | 进 git？ |
|---|---|---|
| `build/agents/<name>/` | 可评测 agent 目录（`model.pt` + `deck.csv` + 软链骨架）—— **137 个 / 37 副牌**（e1d7 34 个、9d6e 16 个、0904 16 个…） | ❌ gitignore |
| `models/ppo/<name>.bin` | 训练产出的扁平权重（18,205,408 B）—— **118 个** | ❌ gitignore |
| `logs/meta/<name>_v2_s<seed>/` | v2 面板读数（53 套） | ❌ gitignore |
| `tools/driver_registry.py` + `docs/…-choice-strong.csv` | 名字↔卡组映射、**一格一个驾驶员**的选人矩阵 | ✅ 但只记一个 |

⇒ 单格只有一个强模型的写法**记不住** evo loop 每轮 20 个候选：谁的儿子、什么配方、多少强度，全靠人脑。
所以补一层登记簿：**权重本体不入库（太大），元数据 + 指纹入库**。

### `registry/models.jsonl`（append-only，git 跟踪）

一行一个模型，同一 `id` 取最后一条：

| 字段 | 含义 |
|---|---|
| `id` / `name` / `deck` / `deck_md5` | 身份，`id = "<卡组短名>/<模型名>"`（如 `9d6e/cand9D6ER4`） |
| `agent_dir` / `bin` / `pt` + `*_md5` / `*_bytes` | 权重位置 + 完整性指纹（`.bin` 必须 18,205,408 B） |
| `kind` | `checkpoint` / `chunk` / `swa` / `specialist` / `port` / `baseline` |
| `lineage` | `{round, lineage, parent, anchor_mode, slack_pp}` —— **族谱可重建** |
| `recipe` | `{init, lr, steps, split, kl_coef, league_pct}` |
| `strength` | `{bank: {wr, n, seed}, panel: {tag, seeds, n_cells, excl_7e39, per_cell}}` |
| `gate` | `{pp, need, passed}` —— 该轮晋级判定 |
| `status` / `created` / `commit` | `candidate` / `promoted` / `baseline` … |

**每副牌不止一个强模型** —— 用 `decks/strong_roster.tsv`（由登记簿生成）代替"一格一个驾驶员"：

```
deck                     rank  id                    kind        bank_wr  panel_excl_7e39  panel_cells
dunsparce_abra__9d6e     1     9d6e/cand9D6ED1B      checkpoint  -        59.2             16
dunsparce_abra__9d6e     2     9d6e/cand9D6E_SWA3    swa         -        58.7             1
...
```

选人逻辑（含未来的卡组后验路由）读这张表取 **top-K**，不再假设每格只有一个驾驶员。

```bash
./tools/py tools/model_registry.py backfill            # 把已有 agent 全登记（幂等）
./tools/py tools/model_registry.py rank --deck 9d6e --top 8
./tools/py tools/model_registry.py show 9d6e/cand9D6ER4
./tools/py tools/model_registry.py verify              # 权重存在 + 指纹一致
./tools/py tools/model_registry.py export-strong --top 4 --metric panel
```

**evo loop 自动登记**：每个候选评完（bank 胜率 + 闸门结论）立刻 `registry add` 一条，
带完整 lineage 与配方，所以 5 轮跑完能得到 20×5 棵族谱，而不是一堆分不清的 `.bin`。

## 机器与运维纪律

- **1 台 GPU**（RTX 4090 24G，`/root/ptcg_train_kit/port_repo`）+ **CPU 评估机**（`/root/eval_cpu_kit`，32 核 / 14 worker）。
- **任务一跑完立刻关机**（GPU 按小时计费），并且**永远再挂一个固定时点的兜底关机**
  （`tools/force_finish_deadline.sh`）—— 主链的 watcher 死过两次。
- 关机前**必须先拉回产物并校验尺寸**：`.bin` 必须是 **18,205,408 B**；
  `vs_*.json` 每候选必须 **17 个**。校验不过不关机。
- 产物不许放 `/tmp`（会消失，一次丢过 4 个权重）；`/tmp` 也不许当 askpass 唯一来源。
- 后台任务用 `setsid nohup` + `pgrep -c -f` 自检；**杀进程用字面 PID，不要 `pkill -f` 脚本名**（会杀掉自己的 shell）。
- 详见 `docs/机器与环境搭建清单.md`、`AGENTS.md`。

## 目录结构

```
├── main.py                  # 提交入口（自包含；出包用 make_submission.py）
├── deck.csv  cg/            # 比赛方数据（gitignore）
│
├── port_repo/               # ★ 主线：神经策略
│   ├── native/
│   │   ├── ptcg/            #   C 版引擎环境（与 Python 逐位一致）
│   │   ├── model/           #   CUDA 模型（4.55M）
│   │   ├── src/             #   PufferLib 补丁版（含 KL 锚 loss）
│   │   ├── train_native.py  #   训练驱动
│   │   └── tools/           #   export_tables / native_weights / model_parity
│   └── puffer_ptcg/         #   编译产物 _C*.so
│
├── agents/                  # 规则基线（greedy / rollout_agent / random_baseline…）
├── framework/               # 旧规则线框架（搜索 / 填充器 / 特征），已封存
├── registry/models.jsonl    # ★ 模型登记簿（元数据 + 指纹，权重本体不入库）
├── build/agents/            # 候选权重目录（gitignore）
├── models/ppo/              # 训练权重 .bin/.pt（gitignore）
├── decks/                   # 卡组资产 + strong_roster.tsv（每副牌 top-K 强模型）
├── logs/meta/               # 面板结果 logs/meta/<cand>_v2_s<seed>/vs_<cell>.json（gitignore）
│
├── tools/                   # ★ 主力工具（100+）
│   ├── db04_line.sh         #   训练入口（env 透传 INIT/T/LR/LEAGUE_PCT/KL_ANCHOR…）
│   ├── local_panel_v2.sh    #   本地跑整张 v2 面板
│   ├── panel_paired.py      #   同种子逐局配对检验
│   ├── panel_rank.py        #   候选排名（剔除 7e39）
│   ├── bo3_eval.py          #   单格 Bo3 评估（生产 ABI）
│   ├── swa_avg.py           #   权重平均（tool）
│   ├── build_pool_final.py  #   训练卡池构建
│   ├── driver_registry.py   #   驾驶员注册表（check = 0 error，禁止手改表）
│   ├── evo_loop.py          #   ★ 进化式选育循环（20 候选/轮，bank 闸门 +1.5pp，KL 锚棘轮）
│   ├── bank_audit.py        #   bank 强度体检（A vs bank 胜率 >0.8 或 <0.1 判不合格）
│   ├── model_registry.py    #   模型登记簿（族谱/配方/强度/指纹，append-only JSONL）
│   └── force_finish_deadline.sh  # 兜底关机
│
└── docs/                    # 结论与记录（见下）
```

## 文档索引（读这几份就够）

| 文档 | 内容 |
|---|---|
| `docs/训练路线结论_2026-11-19.md` | **主线结论全集**（§1–§28）：每轮实验的判据、读数、口径修正 |
| `专项训练诊断_2026-11-27.md` | specialist 为什么归零 + 外部 9 份方案对照 + 补足顺序 |
| `AGENTS.md` | 常用流程索引、命名规范、统计纪律、机器纪律（**开工先读**） |
| `docs/机器与环境搭建清单.md` | GPU/CPU 环境搭建、10 类坑 |
| `docs/驾驶员与覆盖规则.md` | 驾驶员表的覆盖规则与固定评测流程（禁止手改表） |
| `LB记录.md` | LB 读数机制（会漂、会冻结）与三次翻车复盘 |
| `别再试.md` | 30 项已关闭方向 + 方法论陷阱（**动手前先看**） |
| `训练手册.md` | 训练/评估的完整操作手册 |
| `高分段架构清单.md` | 公开榜高分方案的可复现架构清单 |

## 使用

```bash
bash fetch_data.sh                    # 拉比赛方数据（首次）
make -C port_repo/native test         # 环境不变量测试（不需要 GPU）
bash port_repo/native/build_native.sh # 编译 CUDA 扩展（需要 nvcc，1~2 分钟）

# 训练（GPU 机器上）
bash tools/db04_line.sh               # 默认配方 400k 步
INIT=/root/cand0904R1.bin T=2000000 KL_ANCHOR=/root/cand0904R1.bin KL_COEF=0.005 \
  bash tools/db04_line.sh             # KL 锚实验

# 评估（CPU 机器上，或本地）
bash tools/local_panel_v2.sh <候选> 6
PYTHONPATH=build/port_plain:. ./tools/py tools/panel_paired.py --a <新> --b <对照> --tag v2
```

## 当前方案：进化式选育循环（evo loop，2026-11-27 定稿）

单线对位特化已证伪（权重位移只有 0.0007%~0.0016%），改成**多族并行训练 + 逐轮选育**。
工具：`tools/evo_loop.py`（本地驱动）+ `tools/bank_audit.py`（对手体检），面板仍走
`tools/panel_on_host.sh` / `dispatch_panel.py`。

### 一轮的完整流程

```
第 r 轮
 ├─ 0. 族首 = 上一轮晋级的模型（第 1 轮：同牌全部 agent 里取最强 4 个，见下"起始池"）
 ├─ 1. bank 体检：族首 × 每个冻结 bank 各 450 局 → 逐族得到"可用 bank 列表"（剔除太强/太弱的）
 ├─ 2. 每族训练 4 块 × 1M 步（共 4M）：
 │      块 k 的 INIT   = 上一块的输出（最新的自己）
 │      块 k 的 KL_ANCHOR = last-best 棘轮锚（见下），KL_COEF=0.005
 │      配方：LR=1e-4 + 块内 cosine 退火（MIN_LR_RATIO=0.1）；块间热启动故不做 warm-up
 │      块 k 训完 → 450 局 vs 可用 bank → w_k（同时用于"要不要换锚"和"候选评分"）
 ├─ 3. 候选 = 4 族 × (4 个块输出 + 1 个族内 SWA) = 20 个
 ├─ 4. 晋级闸门（下面表）→ 过线者按 w 排序取前 4（每族最多 2 个）
 ├─ 5. 面板复核：晋级第一 vs 本轮族首最强，3 种子 × 17 格 × 150 局配对（只报告，默认不阻断）
 └─ 6. 一个都不过闸门 → 停止训练、拉回产物；否则进入下一轮（最多 5 轮 = 80M 步）
```

### KL 锚：追「最新的自己」（last-best 棘轮）

锚**不是**族首、更不是 genesis。每块训完立刻用 450 局判定：

| 判定 | 动作 |
|---|---|
| `w(块) ≥ w(当前锚) − ANCHOR_SLACK_PP`（默认 1pp） | 下一块的 `KL_ANCHOR` 切到这块，`best_w = max(best_w, w)` |
| 差得更多 | 保持上一个最好的锚（防止锚到噪声块） |

训练里打的 `akl` 就是这项约束的实际值；跨轮时下一轮族首 = 本轮晋级模型 ⇒ 锚链自然延续。

### 晋级闸门（对冻结 bank 的 450 局平均胜率）

| 候选 | 晋级线 |
|---|---|
| 块输出（族 A1 的第 k 块） | `w(块) ≥ w(族首 A1) + 1.5pp`（原话："A1 对 bank B 平均胜率 50，那你至少得有 51.5"） |
| 族内 SWA | `w(swa) ≥ max_k w(块_k) + 1.5pp`（原话："A1 50, A2 51，那 r1Aswa 至少需要 52.5"） |

族级限流 `MAX_PER_LINEAGE=2`，防止 4 个 SWA 全来自同一族（下一轮退化成 4 个近似相同模型）。

### 起始池（第 1 轮）

不限于"最强 agent"：把**同牌表**的全部 agent 都拉进来 —— 当前 9d6e 有 **15 个**
（`cand9D6ER3/R4`、`cand9D6E_SWA3/SWA4`、`ab9d6e_r1A/r1B/r2A`、`b9d6e`、`p9d6e`、`m9d6e`、
`ph3_9d6e_v2`、`port_on_9d6e`、`cand9D6ED1/D1B` …），各跑 450 局对 bank，取前 4 当族首。
所以"特化后没涨但也没掉"的模型、strong 矩阵上的驾驶员天然有位置。

### 对手强度（bank）体检 —— 详见上一节

训练前离线体检（`tools/bank_audit.py`）+ 训练中在线 `lgw` 逐 bank 胜率告警；
胜率落在 **(0.1, 0.8)** 之外 ⇒ 该 bank 不得作为这台 learner 的训练对手，逐族剔除。

### 参数与产物

| 参数 | 默认 | 说明 |
|---|---|---|
| `ROUNDS` / `LINEAGES` | 5 / 4 | 轮数 / 每轮族数（每模型 4M 步 ⇒ 总 80M） |
| `STEPS` / `BREAKPOINTS` | 4e6 / 4 | 每块 1M 步 |
| `GATE_PP` | 1.5 | 晋级所需 pp |
| `ANCHOR_SLACK_PP` | 1.0 | 棘轮容差 |
| `BANK_N` | 450 | 候选/体检的 bank 局数 |
| `BANKS` | `/root/league_g0003/bank_0/1.bin` | 冻结对手的 `.bin` 列表；**必须与 `BANKDECKS` 一一对应** |
| `BANKDECKS` | 空 | 每个 bank 的卡组（`decks/pool_field` 短名）；留空 = 全部用学习者的 `DECK`（同牌 league）。多 archetype bank 必须显式给 |
| `BANK_LO` / `BANK_HI` | 0.1 / 0.8 | 对手强度合格带 |
| `PANEL_SEEDS` | 950000,950001,950002 | 面板复核种子 |
| `LR` / `KL_COEF` / `LEAGUE_PCT` | 1e-4 / 0.005 / 0.08 | 训练配方 |
| `MAX_PER_LINEAGE` | 2 | 族级限流 |
| `PANEL_GATE` | 0 | 置 1 则面板配对差也要 ≥ +1.5pp 才放行 |

产物：`models/ppo/evo_r<r>_L<i>_c<k>.bin`（块）、`*_swa.bin`、`logs/evo/round<r>_bank_audit.json`、
`logs/evo_state.json`（断点续跑）、`logs/meta/<候选>_v2_s<seed>/`。

```bash
./tools/py tools/evo_loop.py --dry-run            # 只打印逻辑，不占机器
# ⚠️ --dry-run 会写 logs/evo_state.json（假族首）；真跑前先清掉，否则会从假状态续：
rm -f logs/evo_state.json
GPU=root@<gpu> GPU_PORT=38237 EVAL_HOST=root@113.44.139.218 \
  ./tools/py tools/evo_loop.py                    # 真跑；断了从 state 续
```

> **bank 与 deck 必须对齐**：`train_lineage` 现在会显式传 `BANKDECKS`（2026-11-28 修）。
> 不传时冻结 bank 的卡组会按卡池权重随机抽，和 `audit_banks`（用 DECK 评估）对不上。
> **评估吞吐**：`pick_initial`（15 个同牌 agent）和 `audit_banks`（4 族 × N bank）都在**本机**跑
> 450 局/项；12 核本机会很慢，建议把编排放 CPU 机，或先按已有 `bank_audit` 结果预筛。

**成本**（SPS≈1600）：80M 步 ≈ 14 h GPU；每轮 bank 评测（块内 16 + SWA 4）约 20 min，
面板复核 3 种子 × 17 格约 30 min/model。开机前先挂 `tools/force_finish_deadline.sh` 兜底，
跑完拉回 + 校验（`.bin` = 18,205,408 B、面板每候选 17 格）再关机。

### 还没做的（按价值排序）

| 优先 | 做什么 | 判据 |
|---|---|---|
| 1 | 跑通 evo loop（9d6e 起手） | 至少一轮有候选过 +1.5pp 闸门 |
| 2 | **卡组后验路由**（Bayesian 对手卡组预测 + 10% 切换阈值） | 先离线验后验 top-1 准确率（6th 报 99% by turn 2） |
| 3 | 每轮报 `rel_L2` 位移 | <0.01% 就别指望测出胜率差 |
| 4 | **精确 KL**（把锚的 logits 搬进 loss kernel） | 只在 1 有正信号后再做 |

## Research Reset V（2026-12-13）

PPO-DETACHED-MULTISEED-1 已关闭：

- deterministic +1.31pp，95% CI [−0.70,+3.31]pp
- stochastic −5.69pp，95% CI [−10.32,−1.07]pp
- POSITIVE_EFFECT_NOT_ESTABLISHED
- +3PP_EFFECT_NOT_EXCLUDED
- STOCHASTIC_SECONDARY_NEGATIVE_NOMINAL_CI
- DETACHED_SUPERIORITY_NOT_ESTABLISHED
- CURRENT_CONFIGURATION_CLOSED / DEPLOYMENT_HOLD

报告：`docs/PPO_DETACHED_MULTISEED_1_FINAL_COMPLETION_REPORT.md`、`docs/PPO_DETACHED_MULTISEED_1_FINAL_AUDIT.md`、`docs/PPO_RESEARCH_RESET_V.md`、`docs/PPO_MECHANISM_ATTRIBUTION_V1.md`。

不启动新训练、PPO-3C 或部署。

## TACTICAL-SEARCH-0（2026-12-13）

局部战术搜索审计完成，裁决 **B. HOLD_ENGINE_CAPABILITY**：

- 当前生产 `SearchAgent(cfg=None)` 是纯 policy，未执行搜索。
- 历史 SearchBegin 价值路线已 `FROZEN_UNQUALIFIED`；Search Teacher 为 negative。
- SearchBegin 需要猜测隐藏状态，无精确 clone/branch/rollback；hidden/RNG 安全未证明。
- IR13B 只验证条件伤害/KO/奖品，`reachability_status=NOT_CLAIMED`。
- IR11D 局部战术执行 T1/T2 = 0/18 / 0/1，observability 不足。

报告：`docs/TACTICAL_SEARCH_0_FEASIBILITY_REPORT.md`。不启动新训练/对局。

## EXISTING-MODEL-UTILIZATION（2026-12-13）

裁决 **DUPLICATES_CLOSED_ROUTE**：

- 15×17 是 `(own deck, opp deck, own driver, opp driver)` 选择表，不是全局模型排名。
- router 已实测，切换成本 0ms，cov .70/m .10 首次命中 96%，但无 ≥5pp 专家，几乎不触发。
- Mixed League 是训练对手池，不是推理集成。
- 仅 f5f8 行有 +10.5pp 强证据；26c6 +1.7、7e39 +0.1、2617 −2.8、e1d7 +1.3、9d6e +2.1。
- 对手 deck 开局不可知；按对手 deck 路由不合法。

报告：`docs/EXISTING_MODEL_UTILIZATION_AUDIT.md`。

## MODEL-FUSION-0（2026-12-13）

裁决 **C. HOLD_INSUFFICIENT_COMPLEMENTARITY**：

- 三候选同架构/同 base（127 keys / 5,001,164 params），仅 `ARCHITECTURE_COMPATIBLE`。
- 无同状态三候选动作概率、Top1 分歧或 3-way 配对，不能证明误差互补。
- 历史 SWA 有一次 +6.8pp，但后续不稳健；跨 run 平均 +0.4pp。
- `p3_c2_SWA` 权重/17格日志存在，但缺 build/agents 目录、生成记录和同口径基线。

报告：`docs/MODEL_FUSION_0_AUDIT.md`。不生成融合权重、不推理。

## 项目研究冻结（2026-12-13）

```text
PROJECT_RESEARCH_STATUS = HOLD_RESEARCH
AUTOMATIC_NEXT_EXPERIMENT = DISABLED
```

MODEL-FUSION-0 关闭，裁决 `C. HOLD_INSUFFICIENT_COMPLEMENTARITY`。  
Base→Candidate 参数插值是正式历史路线（P5-R1 / Phase6 / R1-1-TXN / P6-T1-I01）；三候选有共同 Base 初始化，但未建立 common basin 或融合性能。  
不自动启动新实验。重启需 A 新监督/数据、B 安全状态分支、C 可复现机制缺陷、D 同卡组错误互补证据之一，并另行授权。

## PTCG-NEXTGEN（2026-12-13）

NEXTGEN-0 完成；NEXTGEN-0R 修正裁决为 **READY_FOR_NEXTGEN_1A_LAUNCH_REVIEW**（仅 128 局资格验证，未授权）。

- 现有模型已是 PTCGTransformer + token/entity encoder + 合法动作交互评分器，不是简单 MLP。
- 拟议 Entity-Action Network 与现有架构大量重叠；优先方案 A：现有架构增加 Q 头。
- 正常对局 Top1/Top2 随机干预在原理上安全，但需要新生产 logger。
- phase0a 300 局外部资格率 100%（cand26c6M）；cand0904R1 资格率仍 NOT_ESTABLISHED。3pp 在 r=1.0 约 8.7k starts，r=.30 约 29k starts。
- 不启动 NEXTGEN-1；new games 0，optimizer 0，remote OFF。

文档：`docs/PTCG_NEXTGEN_ROADMAP.md`、`docs/PTCG_NEXTGEN_0_REPORT.md`、`docs/PTCG_NEXTGEN_1_PROPOSED_PROTOCOL.json`。

## PTCG-NEXTGEN-1A（2026-12-13）

真实生产随机干预资格验证完成：

- 128 / 128 games，0 errors
- 128 / 128 eligible games，100% Wilson 95% CI ≈ [97.1%,100%]
- 128 interventions，Top1 74 / Top2 54
- 5,299 / 5,299 model-controlled states have raw
- 128 / 128 terminal linkage
- 33.3 MB / 205.6 s local

裁决 `NEXTGEN_1A_PASS_READY_FOR_1B_REVIEW`。  
不证明动作价值或战力提升；1B 需单独预算审批。

报告：`docs/PTCG_NEXTGEN_1A_REPORT.md`、`docs/PTCG_NEXTGEN_1B_PROPOSED_PROTOCOL.json`。

## PTCG-NEXTGEN-1B-A（2026-12-13）

真实随机干预数据 + Q/V 头筛选完成：

```text
3,136 games / 0 errors
3,136 eligible / 3,136 interventions
train/val/test = 2192/464/480
Q val MSE .23120 / no-action .21919 / V .21957
validation Q rule gain -0.00216
internal test +0.00417 CI [-0.0264,+0.0347], coverage 11.67%
```

裁决 **C. Q_INCREMENTAL_RULE_VALUE_NOT_SUPPORTED**；1B-B 未授权。  
原模型未更新；remote OFF；deployment HOLD。

## PTCG-NEXTGEN-1B-A 关闭（2026-12-13）

```text
1B-A = CLOSED_SCREEN_NEGATIVE
1B-B = NOT_AUTHORIZED
Q incremental value = NOT_ESTABLISHED
policy improvement = NOT_ESTABLISHED
action-value general feasibility = UNRESOLVED
```

随机化审计：3136 unique gid/seed，分配可重建；Top1 1645 / Top2 1491，二项 p≈.00628，判定 `PASS_WITH_SAMPLING_IMBALANCE`。  
学习曲线/特征缓存/Q checkpoint/CPU/峰值内存缺失项已标记 NOT_COMPUTED/NOT_SAVED/NOT_MEASURED。  
不自动追加对局或重新训练。

## SLOWKING-MASTERY-0（2026-12-13）

SM-0 完成，裁决 **A. READY_FOR_TARGETED_DEFECT_REPAIR_REVIEW**，仅限隔离修复审查。

- 生产 Engine hash 已记录；Boomerang 运行时 fixture `FIXTURE_NOT_AVAILABLE`，0 引擎缺陷确认。
- 确认 1 个信息缺陷：C03 顶牌身份/顺序未编码；Encoder 只有 `TOP_KNOWN/TOP_IS_ATTACK/TOP_AFFORDABLE/TOP_SET_THIS_TURN`。
- 已实现 TurnFunctionalState、AttackConsequence、AttackerLifecycle 合成测试。
- 0 新对局、0 SearchBegin、0 模型 forward、0 optimizer、remote OFF。

文档：`docs/SLOWKING_MASTERY_ROADMAP.md`、`docs/SLOWKING_MASTERY_0_REPORT.md`、`docs/SLOWKING_MASTERY_DEFECT_REGISTRY.json`、`docs/SLOWKING_MASTERY_NEXT_PROPOSED_PROTOCOL.json`。

## SM-KT01-2R（2026-12-13）

```text
A. READY_FOR_UNPAIRED_VALIDATION_REVIEW
```

- Engine 无 seed/初始状态 API：`ApiBattleStart` 使用 `std::random_device`，shared-initial pairing 不可实现。
- 严格同形状单线程数值测试：A/B=0、unknown B/C=0、same-shape repeat=0、cross-process=0、Top1 stable=1.0。
- 新方案 `SM-KT01-2U`：2,400 exact + 2,400 masked，独立随机、cell 等权、独立 bootstrap；未授权。
- new games 0；optimizer 0；remote OFF。

文档：`docs/SLOWKING_MASTERY_KT01_2R_REPORT.md`、`docs/SLOWKING_MASTERY_KT01_2U_PROPOSED_PROTOCOL.json`、`docs/ENGINE_REPRODUCIBILITY_AUDIT.md`。

## SM-KT01-2U-R1（2026-12-13）

```text
COMPLETED_WITH_6_INVALID
B. INCONCLUSIVE
```

Canary 32/32；formal 4,800 started / 4,794 valid；C−B +0.23pp，95% CI [−1.23,+1.73]pp。  
目标 +3pp 未达到；不部署、不追加样本。

## SM-KT01-2U-R1 完整性复核（2026-12-13）

```text
C. EXECUTION_ERROR_NOT_RECOVERABLE
```

seat=1 的 2,397/2,397 全胜不是真实战力结论：worker 复用 `Opp` 且未重置对手 Tracker，导致跨局污染。  
4,794 局正式结果判定无效；历史失败资产被 R1 部分覆盖。需修复 opponent reset 后用新预算重跑。

## SM-KT01-2U-R2（2026-12-13）

```text
HOLD_ENGINEERING_RELIABILITY
```

`ResetOpp` 修复使 seat1 全胜异常消失（debug 5/32、canary 6/16），但 debug 实际 64 局超过授权 32，预算合同失败；正式统计未开始。不补跑、不启动 R3。

## EVAL-INFRA-RESET-0（2026-12-13）

```text
A. READY_FOR_RUNTIME_QUALIFICATION_REVIEW
```

公共评价基础设施：

- `dev/eval_infra/contracts.py`：BudgetController、GameSession/AgentSession、RunnerContract、score、目录/原子写、paired guard。
- `dev/eval_infra/preflight.py`：统一启动资格。
- `dev/eval_infra/test_infra.py`：F01–F10 故障注入，全部 PASS。

0 games / 0 battle_start / 0 model forward；真实 Engine 资格尚未声明。

## EVAL-INFRA-QUALIFICATION-1（2026-12-13）

```text
B. HOLD_RUNTIME_INTEGRITY
```

Preflight 与 F01–F10 通过，但首次真实 base 8 局在 `R.one -> runner.act` 处失败：`NormalAgent` 缺少 `act`。8 次 battle_start 计入预算，0 有效终局；EVAL-INFRA-V1 未签发。

## EVAL-INFRA-QUALIFICATION-1R（2026-12-13）

```text
A. EVAL_INFRA_V1_RUNTIME_QUALIFIED
```

真实 Engine 48 局：regression 4、base 4、adapter 16、multi 24（8 受控中断）。40 个有效终局，四格各 10；first==planned 40/40；额外预算和 resume 均拒绝。新增 48/56，全局 5,078/5,086。V1 仅覆盖 NormalAgent/TopSearchAgent/R.one/固定对手。

## RESEARCH-RESTART-0（2026-12-13）

```text
A. READY_FOR_TARGETED_TACTICAL_RESEARCH_REVIEW
```

V1 归档修正：40 个有效终局 = regression4 + base4 + adapter16 + multi16（另有 8 个受控中断）。  
提出 2 个候选：C1 L3 回合内功能完成度审计；C2 L2 即时击倒/奖赏机会审计。  
0 games / 0 battle_start / 0 forward；不自动启动候选。

## TACTICAL-AUDIT-1（2026-12-13）

```text
C. POTENTIAL_OMISSIONS_ONLY
```

- C1 L3：2,636 END states（目标5,000，缺2,364）；308 E1 / 257 games；attach 74/197、evolve 220/248、attack 39/39。
- C2 L2：20,072 attack-eligible；0 KO evaluable；无伤害表，`D. HOLD_INSUFFICIENT_OBSERVABILITY`。
- 0 E3、0 E2；自动复核100/100，人工复核未执行。
- 0 new games / 0 forward / 0 optimizer；不启动修复/训练/部署。

## TACTICAL-AUDIT-1R（2026-12-13）

```text
C1 = D. POTENTIAL_OMISSIONS_ONLY_CLOSE_HISTORICAL_ROUTE
C2 = E. HOLD_INSUFFICIENT_OBSERVABILITY
```

- 复算保持 74/197、220/248、39/39、640/640、308 E1 / 257 games；39/2,636=1.48%。
- 39 个攻击案例：严格规则 0 deterministic KO、0 certain win；Eon Blade 200 vs HP160 保留 UNVERIFIED。
- AllAttack 1,755 / AllCard 1,431；2,000 样本 173 严格支持 option、26 option 级 KO，无 prize/胜负结算。
- 后果关联仅描述；Slowking 漏斗 NOT_COMPLETED（deck/version/serial 缺失）。
- 0 games/forward/optimizer；0 repair candidates；历史 trace 路线关闭。

## SLOWKING-CAPABILITY-1（2026-12-13）

```text
C. CAPABILITY_MEASURED_NO_VERIFIED_DEFECT
```

136 局（8 qualification + 128 formal），0 errors；原始 cand26c6M，无 KT01。  
M1/M4 已测量；M2 潜在未使用；M3/M5/M6 观察性不足；0 缺陷、0 repair、0 research candidate。  
new starts 136/144；global 5,214/5,222；V1 `contracts.py` 增加 qualification phase，未重新取得全量 V1 资格。

## SLOWKING-CAPABILITY-1-CLOSE（2026-12-13）

```text
EVAL-INFRA-V1 = ORIGINAL_FROZEN_VERSION_RESTORED
RUNTIME_QUALIFICATION = ORIGINAL_SCOPE_ONLY
SLOWKING-CAPABILITY-1 = B. PARTIAL_CAPABILITY_MEASUREMENT_COMPLETED
```

- `contracts.py` 精确恢复到 `d250aab…`；F01–F17、preflight 通过；global 5,214 未重置。
- 136 局（8+128）保留，但标记 `EXECUTED_ON_MODIFIED_DEPENDENCY`，不追溯原始 V1 资格。
- 修正分母：736/2100/713/805 是 option/decision 级，不是回合数；回合级为 309/634/209/306。
- M1 C、M2 D、M3 E、M4 C、M5 E、M6 E；E1/E2/E3=0；repair=0。
- 0 new games；reserve 8 关闭。

## HISTORICAL-EVAL-RELIABILITY-1（2026-12-13）

```text
A. HISTORICAL_EVAL_DEFECTS_CONFIRMED_REEVALUATION_WARRANTED
```

- 审计 12 个高价值历史评估；确认 E04 NEXTGEN-1A、E07 KT01-2U-R1 对手状态复用；E08 预算违规。
- E01 PPO-FORMAL、E02 PPO-DETACHED 的 paired 设计无 Engine 初始状态资格；可尝试独立重算，未完成。
- 模型资产：165 个 checkpoint 文件 / 98 unique hash；1 个重评候选（Detached seed20261213-0009，partial asset）。
- 0 new games/forward；不自动重评/训练/部署。

## HISTORICAL-EVAL-RELIABILITY-1R（2026-12-13）

```text
B. STATISTICS_RECOVERED_NO_REEVALUATION_WARRANTED
```

- E01 PPO-FORMAL 恢复：−0.227pp CI [−2.659,+2.250]，INCONCLUSIVE。
- E02 PPO-DETACHED 恢复：+1.31pp CI [−0.694,+3.333]；seed +0.83/+2.58/+0.50。
- 三个 Detached candidate 参数身份已确认；`0009_after.pt` 与 `seed0_candidate.pt` 参数相同，文件封装不同。
- NEXTGEN-1B 未复用 1A 数据，1B 采集路径无确认共享 Opp；1A 仍为状态污染。
- 0 新对局；短名单 V2 = 0；不重评/训练/部署。

## HISTORICAL-MODEL-RANKING-1（2026-12-13）

```text
B. EXISTING_MODEL_SCREENING_WARRANTED
```

- E01/E02 的 pair-cluster 与 arm-independent 交叉验证结论不变：INCONCLUSIVE。
- MODEL-SELECT-1：1500 局、0 invalid、seat 750/750；每 task 新建 learner/Opp；first_player 全为0，不能分离 seat/first。
- 15×17 255 格：37 table-recoverable、87 unverified、131 init/missing、0 fully verified；不是全局模型排名。
- 筛选名单：Track A=0；Track B=2 exploratory（cand9D6ER4、candf5f8E）。
- 0 new games；不自动筛选/训练/部署。

## EXISTING-MODEL-SCREENING-1（2026-12-13）

```text
A. EXISTING_MODEL_SCREEN_POSITIVE
```

- 3,200 局正式筛选完成，0 invalid；四模型各800局，64 个 model×opponent×cell 格各50局。
- A cand0904R1 59.38%；B cand26c6M 25.94%；C cand9D6ER4 62.63%；D candf5f8E 50.75%。
- C−A +3.25pp，CI [-1.38,+7.75]；2 对手分层为正，但 9D6 −23.0pp / 3EAA −12.5pp，`MATCHUP_RISK=true`。
- D−A −8.63pp；C 仅进入独立确认草案，不部署。
- 3,265 new battle_start；global 8,479/8,510；remote OFF。

