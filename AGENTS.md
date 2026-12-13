# AGENTS.md —— 接手这个仓库前先读（给 AI 助手 / 新会话用）

工作目录：`/home/zhang/code/kaggle/the-pokemon-company`
（每次 `bash` 都要显式 `cd`，默认 cwd 不是这里；`./tools/py` 是仓库内 python 包装器。）

## 0. 有现成方法就别重新推导（用户 2026-11-18 明确要求）

| 要做的事 | 照这份做 | 别做 |
|---|---|---|
| **抓排行榜高手的回放** | **`docs/抓对手回放.md`**（四步链路 + 8 个坑 + 抓完怎么分析）；一键：`./tools/py tools/fetch_team_replays.py --top 20 --per-team 20 --out epsoide_top20 --sleep 1.5` | 别再从 CLI 试探"榜单怎么下、回放怎么取" |
| 提交 Kaggle | `python3 tools/kaggle_submit.py <tar.gz> "<说明>"`（上传域名 IP 被黑洞时会自动钉可达 IP） | 别用裸 `kaggle competitions submit`（会卡在 0%） |
| 提交包 | `bash tools/make_sub.sh <agent名> [deck.csv]`（文件名 ≤30 字符，否则 Validation 失败） | — |
| 训练收尾 | `GPU_HOST=… FINAL=… RUN=… NAME=… DECK=… bash tools/finish_run_generic.sh`（md5 校验→转 pt→关 GPU→推 CPU→面板→聚合→关机） | 别手搓 rsync/转换 |
| 多候选派发 | `bash tools/serial_dispatch.sh <host> "cand:cell1 cell2" ...` | 别同时起两个 `dispatch_panel.py`（会互相抢空闲机判定，两个队列都不推进） |
| 评估机连不上 | 直接改本地跑：`bash tools/eval_candidate_local.sh <cand> "<cells>"`（不用问） | 别干等 |

## 1. 卡组/驾驶员的命名与标注（用户要求）

- 提到一副牌**不能只给 4-hex id**，要给：**卡组名 + 最高分玩家 + 该玩家分数 + 牌子在天梯的胜率/局数**。
  用 `./tools/py tools/deck_label.py <4hex>` 生成，例：`abra_kadabra__f5f8（最高分 YumeNeko 1145，该牌 55.3%/532 局）`。
- 卡组身份 = `sha256(','.join(sorted(60 个卡号)))[:8]`；池子文件名 `<archetype>__<8hex>`。
- 一个实体一个名字；驾驶员名不要等于卡组 4-hex id。

## 2. 统计纪律（写死，不许事后放宽）

- 逐格结论：**Δ≥5pp 且合并 n≥400**；整行结论：Δ≥1pp。
- 面板 n=200/格 ⇒ ±6.9pp；n=150/格 ⇒ ±8pp。差 1–2pp 一律视为噪声，别包装成"提升"。
- 改动前先写下判据（预注册），跑完只报"过了/没过"。

## 3. 机器纪律

- 训练：GPU 跑完 → **md5 校验 → 转 pt → 立刻关机**；评估：结果 **拉回并校验数量后** → 关机。
- **收尾必关机并验证（用户 2026-11-28 要求，硬规矩）**：顺序固定 ①结果拉回 ②校验数量/大小
  ③`shutdown -h now` ④**再 ssh 一次确认**（`bash tools/check_host_off.sh <host> [port]` 返回 OFF 才算完）。
  无人值守任务开工前必须预挂 `force_finish_deadline.sh`；每轮收尾在回复里列出用过的 host 并逐个确认已关。
  别把"已发关机命令"当成"已关机"：2026-11-28 的 CPU 机发完命令后约 20 s 才真正断网。
- **评估不在开发机本地跑（用户 2026-11-28 要求，硬规矩）**：面板 / bank 体检 / 候选评估一律用
  CPU 评估机（`EVAL_HOST`），开发机只做编排、拉回、分析。本机 450 局要 8–14 min，32 核 CPU 机约 4–6 min；
  59 次体检在本机会拖到 10 h+。`tools/evo_loop.py` 的 `eval_bank` 目前还是本地执行，**待改成走 EVAL_HOST**。
- **续训（同 RUN 目录再跑）必须防"旧 final.bin"（2026-11-23 踩到，代价：杀掉一次 4M 续训）**：
  `finish_via_wrapper.sh` 只看"大小对 + 两次不变"，于是续训时**上一轮的 final.bin 还在**，
  会被当成新产物立刻拉回并关机。规矩：①续训前 `rm -f $OUT/$RUN.bin`（或先改名）；
  ②收尾脚本一律带 `SINCE=<启动 epoch>`，只认 mtime 不早于启动时刻的 final.bin。
- **关机三道闸（2026-11-22 用户要求补第三条）**：①任务完成即关（`finish_via_wrapper.sh` /
  `finish_panels_v2.sh`，**校验通过才关**）；②相对时间兜底 `force_finish_deadline.sh WAIT_MIN=`；
  ③**固定时钟点兜底** `force_finish_deadline.sh AT=HH:MM`（跨零点自动顺延到明天）。
  ②③都会先尽力拉一次结果再无条件关机 —— 但注意：**AutoDL 容器里不能用 systemd 定时器**
  （`shutdown -h 23:30` 会立刻挂机），所以定时一律用"本地 sleep 到点 + ssh 关机"这种形式。
- **双重保险（2026-11-19 用户要求）**：在任何机器上开工前，先挂一个 systemd 兜底定时关机——
  `bash tools/arm_deadline_shutdown.sh <host> 02:00`（或派发时带 `DEADLINE=02:00`）。
  原因：看门狗靠"日志标记 + 结果数量"，一旦调度器被中断或 ssh 因主机指纹失败，
  脚本会**退出但不关机**，机器空转（已经发生过两次）。定时关机由机器自己执行，不受我这边的进程/网络影响。
- **新物化卡组后要把池子同步到评估机**，否则远端 `make_agent_dir` 找不到 deck.csv（2026-11-19 踩过）：
  `rsync -az -e ssh --include '*.csv' --exclude '*' decks/pool_field/ <host>:/root/eval_cpu_kit/decks/pool_field/`
  再把 `decks/testset_meta_real.tsv`、`tools/driver_registry.py` 一起推过去。
- **所有跨机 ssh/scp/rsync 都要带 `-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null`**：
  新机器第一次连接时没这条会 `Host key verification failed`，而收尾脚本会把"连不上"当成机器已释放
  ⇒ 2026-11-19 就因此把面板跑到了开发机本地（用户明确禁止），并且让 123 关不掉机。
- 中途不要用 `pgrep -f "<字面量>"`：会匹配到自己那条 ssh/bash 命令行（`pkill` 把自己 shell 杀了 3 次）。用中括号形式 `[e]val_pair`。
- `ssh` 端口是小写 `-p`（大写 `-P` 是 tag 选项，会白等 4 小时）。
- 不要长 sleep 等任务；起任务后 12–20 s 内做一次探活，之后靠日志轮询。

- **提交后 1 小时内不记分、不下结论（用户 2026-11-22 要求）**：头 1 小时读数会剧烈变化
  （实测 600.0 → 700.2 → 901.4），`tools/lb_log.py` 默认 `--min-age-min 60` 自动跳过太新的提交。
- **LB 分数会随时间漂，禁止"读一次就下结论"（2026-11-22 踩到）**：同一个提交
  `c0904R1` 依次读到 701.9 → 919.9 → 1025.3 → 971.9。规则：
  ① 每次读分都跑 `./tools/py tools/lb_log.py` 追加到 `data/lb_readings.tsv`；
  ② 比较只用同一时间窗的读数，且至少 3 次取中位（`--show` 直接给中位/区间）；
  ③ 面板数不要和 LB 混用口径：`tools/real_panel_agg.py` 的「合计」含 24.5% 的 `tail_mix`（固定 57.6%），
     和历史基线（只对实测 17 格归一）不可比 —— 比面板一律用 `./tools/py tools/panel_rank.py`。
- **打法体检表（2026-11-22 新增，用户指定的分析法）**：面板胜率会抖，**策略指纹不会**。
  用 `tools/style_metrics.py` 五项指标（贴能/局、攻击/局、撤退/局、进化/局、首攻回合）对比同一对位的
  高分真人（`tools/matchup_diff.py` 看招式与卡组差异）。当前结论：我们的驾驶员系统性"更慢、更爱撤退、
  更少贴能/攻击"（e1d7 打 7e39：贴能 75%、攻击 78%、撤退 173%）。
  **候选闸门**：`--gate` 三项不过 ⇒ 面板涨了也按噪声处理。
- **面板口径：用「全格加权」（含 7e39），不要剔除它（2026-11-22 更正）**：
  曾一度认为要剔掉 34.9% 权重的 `ogerpon_7e39` 才能对上 LB —— 那是只有 2 个 LB 点时的误判。
  拿到 5 个点后实测（v1/v2 都一样）：

  | 口径 | 与 LB 的 Spearman |
  |---|---|
  | **全格加权** | **+1.00** |
  | 剔除 7e39 后 | +0.80（`a47a` 破功：剔除后 50.1% 排第 3，真实 LB 574.7 垫底）|

  原因：7e39 占真实场 34.9%，"打不过 7e39 的牌在真实场就是吃亏"这件事本身是真的，
  剔掉它等于把这项真实劣势藏起来。**面板只用来排序选牌，不要拿绝对值去预测 LB**
  （同样 53% 的 0904 是 976 分，45% 的 3eaa 是 894 分，线性关系不存在）。
- **v2 测试集（2026-11-22 起）**：`decks/testset_meta_real_v2.tsv` 把 5 格的对手换成了更强的现役驾驶员
  （3eaa→cand3EAAR1 / e1d7→candE1D7R4 / 0904→cand0904R1 / f5f8→candf5f8E / 9d6e→cand9D6ER4）。
  面板结果落在 `logs/meta/<候选>_v2_s95*`（tag 隔离），母表/投资分**优先取 v2**，没有 v2 才退回 v1。

## 4. 每轮都要维护的表（别让表变旧）

**性能（2026-11-22）**：全流程 245 秒 → **热缓存 6 秒 / 冷缓存 23 秒**。
瓶颈是 `required_decks.py` 解析 `epsoide_top*/` 700+ 个回放（占 120 秒，且被调用两次）——
现在 ①按"文件清单+mtime+size"指纹做磁盘缓存（`data/cache/`，已 gitignore）；②冷启动用**多进程**（8 进程，
不是线程：json 解析 + decks_of 是纯 CPU，GIL 下多线程几乎无收益，实测只快 0%）；③`model.pt` 的 md5
按 (mtime,size) 缓存（28 副牌 × 每个 agent 20 MB 的重复哈希是另一个隐性开销）。
**注意**：缓存 key 只含 `epsoide_top*/` 的文件指纹——新增回放会自动失效重建，不用手动清。

`bash tools/refresh_tables.sh` 会重算（**任何一步失败都非零退出，不许跳过**）：
① 母表 → ②③ 交付表 → **④ 必须卡组清单 → ⑤ 补必须卡组的驾驶员（BC/init）** → ⑥ 名字校验
→ **⑦ 投资分 → ⑧ 覆盖校验（必须卡组一条不漏）** → ⑨ 方案A 测试集。

- **训练资源按投资分排**：`docs/卡组天花板与投资分.csv`。
  公式 `投资分 = 100 × (缺口G × 覆盖C × 高峰H)^(1/3)`，
  口径见 **`docs/投资分口径.md`**（用户 2026-11-19 要求：向**高分卡组 + 高覆盖率**倾斜，
  缺口 = 远端高分 − 我们在这副牌上的分）。
- **牌序唯一来源 / 唯一写入口：`tools/deck_order.py`**（2026-11-20 用户要求"从生成这一步就排序"）。
  排序规则：**短名 ASCII 序 —— 数字在字母前，内部按字符顺序**（`sorted()` 即可，统一转小写）。
  严禁手改 `decks/deck_order.txt` 或硬编码牌序；增删牌走 `tools/add_highscore_decks.py` /
  `tools/merge_similar_decks.py`（它们调 `deck_order.save()` 自动排序）。
  刷新第 ⓪ 步会跑 `deck_order.py check`，牌序不统一就整条刷新失败。
- **必须卡组**（17 格 ∪ 母表 ∪ 榜前 N 队≥10 局用过的牌，现在 28 副）见 `docs/必须卡组清单.csv`；
  缺驾驶员会被自动补成 `bc_<4hex>`（该原型有 BC 权重）或 `init_<4hex>`（端口权重），并登记注册表。
- **卡组淘汰机制**：`tools/prune_decks.py`（口径见 **`docs/淘汰机制.md`**）——
  弱（强度全场最低）+ 无格压力（<55%）+ 环境无覆盖（<2%）三条同时成立才淘汰，冠军级（天花板≥1500）保护；
  产出 `docs/卡组淘汰与新增建议.csv`。刷新第 ⑨ 步是 `--check` 硬闸门：该淘汰却还留在表里就非零退出。
- 旧脚本 `tools/build_investment_table.py` 已降级为**库**（提供真实份额权重/母表/天花板规则/17 格面板分），
  被 `tools/build_investment_score.py` import；不要再直接跑它生成投资分。

## 5. 当前状态入口

- 计划与结论：`docs/下一步计划_2026-11-18.md`（§7 e1d7 专项、§8 面板与 LB 口径失准）
- LB 读数历史：`LB记录.md`
- 提交复盘：`docs/提交复盘-输在哪里.md`

## 6. 长任务 CPU 资源调度规范（2026-12-10）

大样本评估/推理前先做 30–128 条 smoke，测量实际决策/秒、单任务墙钟、峰值 RSS 和可用核数。
用实测吞吐估算总时间，不沿用历史机器吞吐直接承诺。

- 小于 30 分钟：优先本地 CPU，记录 machine、cores、threads、batch、decisions/s、预计/实际 wall。
- 超过 30 分钟：比较本地与历史最快兼容 CPU 环境；不要默认把数小时任务压在本机。
- 超过 1 小时：先提出明确的高性能 CPU 方案和资源授权，再执行；不得为了省事静默串行数小时。
- 评估任务必须经 guarded launcher；预算、lifecycle、raw reconciliation 不得绕开。
- worker 数、batch、threads 要写入 manifest；不得仅凭 CLI 参数名推断任务数量语义。
- CPU time / peak RSS 无法可靠测量时写 NOT_MEASURED，不得伪造。
- 长任务失败/中断同样计预算，不退款、不静默重试。

## 多对手与泛化优先（2026-12-12，PPO-NEXT-1-DIAG-V2 后）

项目最终目标是提高 Agent 在不同对手、不同卡组、不同策略风格下的综合实战能力，而不是针对单一固定对手专项优化。

- 单对手 PPO 只保留为受控研究实验，不是后续正式训练的默认菜单。
- 后续优先：多对手混合 PPO、历史模型快照对手池、多卡组对局覆盖、独立 Meta Panel、League Training。
- 不得把针对单一对手的胜率提升直接解释为 Agent 整体实力提升。
- 正式评估应包含未参与该轮训练的独立对手或 Meta Panel；固定训练对手结果只能称“该环境内收益”。
- 训练/评估必须区分游戏采样权重与实际决策样本权重，避免长局对手主导 PPO 梯度。

## 机制诊断结论（2026-12-12，PPO-MECHANISM-1）

- PPO 训练/评估使用 softmax + multinomial；部署使用 temp=0 argmax，二者不是同一行为策略。评估必须同时报告 stochastic 与 argmax（若适用）。
- 在 256 条真实 M 上，Actor/Critic 共享 transformer trunk 梯度 cosine = -0.3139；但 4 个独立 minibatch 为 -0.314/+0.353/+0.147/+0.174，仅 1/4 为负，不能宣称持续性冲突。
- `reverse=False` 下实际 first-player 恒为 0，seat 与先手混杂；后续要么显式改变先手，要么不声称 first-player 分层。
- ledger 并发读写已用独立 lockfile + `fcntl.LOCK_EX` 修复；未来 train_logs 必须逐 minibatch 持久化，空 logs 禁止继续。
- 下一轮最小可证伪方向：多对手 Reference PPO + critic 共享主干梯度隔离 + policy/deployment 一致性；不得只换对手菜单重复 2000 局。

- DETACHED_CRITIC 已实现并通过 fixture：初始 logits/value 一致，detached critic shared-trunk 梯度为 0，value head 梯度非零；正式训练前仍需 train_logs 验证。
- first-player 在当前 reverse=False 下恒为 0，seat 与先手混杂；四格先手控制尚未实现。
- local KL early stopping 与分段 rollback 尚未实现，不能声称已减少整轮浪费。
- PPO-MIXED-2-PILOT 因引擎无法独立控制 seat 与 first-player 在启动前停止；`battle_start` deck0 固定先手，`reverse_player` 不能实现四格。不得用计划字段冒充实际先手。修改 ABI 或改合同前不启动 Pilot。
- PPO-MIXED-2 工程验收：四格先手真实 smoke（5局）通过；local KL、分段 rollback、train_logs、ledger 并发有 fixture；但独立 Panel 资格未确认，真实两臂训练/双模式评估未启动。不得把 smoke/fixture 当 Pilot 结果。

## PPO 执行资源与成本优化规范（2026-12-12）

本地机器优先用于开发、调试、工程验收和性能优化；付费远端只用于已经通过本地工程验收的大规模计算。

- 不把远端当作常规调试环境。
- 正式远端开机前必须：本地生产代码验收、跨版本概率一致性、工程问题清零、代码/模型/环境冻结、预算与 ETA 明确、执行脚本就绪。
- 远端开机后先做短时环境兼容性验收；批量采集/评估尽量用满 32 CPU；若无法快速解决工程问题，保存资产并关机回本地。
- 训练位置按实测 wall time、CPU 利用率、云费用、同步成本、跨环境数值兼容性选择；只有跨环境 actual loss Step0 通过，才允许远端采集+本地训练。
- 付费资源效率以“单位费用完成的有效计算量”衡量，不以 CPU 占用率为唯一目标。
- **同一 Step0 数值判定必须在同一 host/runtime（相同 PyTorch/CPU）内完成**；不同机器的重算不能直接判历史轨迹不合格。
- 本轮实测：A0 远程 accepted Step0 4.77e-7，本地同模型同数据重算 9.18e-5；A iter1 本地重算 1.49e-4 只能标 `UNVERIFIED_CROSS_ENV`，不能直接标 FAILED_INTEGRITY。

## 批量训练准入与 Pilot 关闭（2026-12-13）

- Canonical Batch1 单线程仅作为**数值参考及兼容回退路径**，不再定义为长期正式训练架构。
- 下一次大规模 PPO 启动前必须完成批量训练（优先 Batch64）的数值合同与性能准入；未通过时明确记录原因与成本评估。
- Batch64 候选使用全局 minibatch 语义：例如 256 = 4×64 microbatch 梯度累积，一次 AdamW 更新；不得拆成多个 optimizer。
- 策略身份检查（模型 hash、mask、动作、policy version、old_logprob）不得放松；浮点容差另行冻结。
- PPO-MIXED-2-PILOT 已关闭为 `COMPLETED_DIAGNOSTIC`：
  - A Reference deployment 显著负效应；
  - B Detached 相对 Base 未建立正向收益；
  - B−A deployment 有诊断正向证据，但 stochastic 不显著；
  - 独立泛化、非劣效、等效及部署资格均未建立。
- 报告：`docs/PPO_MIXED_2_POST_AUDIT_report.md`、`docs/PPO_BATCH64_QUALIFICATION_report.md`。
- 付费资源必须记录实际计费时长/费用；无法取得时写 `NOT_MEASURED`。

## Anchor 身份与工程重置（2026-12-13）

- `anchor_train_exact_t1.npz` 匹配 cand26c6M；`anchor_0904_exact_t1.npz` 匹配 cand0904R1。两者不可混用。
- `R.guard` 不再有隐式默认 Anchor；必须显式 `ANCHOR_NPZ` 或 `anchor_path`，否则报错。
- 历史 PPO-MIXED-2 训练脚本显式使用 `anchor_0904`，其 Guard 有效；最终 Batch64 admission 的 Guard FAIL 是测量时用了 `anchor_train`，不是模型退化。
- Batch64 最终 admission 仍为 `NOT_PASSED`：update0 参数更新量 relative L2 = 1.05e-3 > 1e-3。不要因 Anchor 修复改写该失败。
- Batch64 production clipfrac/Local KL/approx KL 已修日志实现；local KL early-stop 尚未接入 Batch64。
- 当前端到端主要成本：`R.guard` ~12.7s、Step0 ~4.7s、update ~4.9s；Batch64 没有明显端到端加速。下一步优先 Guard/Step0 批量推理，不再扩大 Batch64 矩阵。
- 报告：`docs/PPO_ENGINEERING_RESET_report.md`。

## 推理加速与训练控制（2026-12-13）

- Guard 批量推理：batch256 约 7.77s vs Canonical 15.07s（1.94x），裁决一致；保留 Canonical 作为阈值附近复核。
- Step0 批量推理虽约 1.85x，但 selected max 3.24e-5 > 1e-5，**不准入**；生产 Step0 继续 Canonical Batch1。
- Batch64 update0 参数更新量 relative L2 仍为 1.05e-3，`BATCH64_LOCAL_ADMISSION = NOT_PASSED`；不要用 Guard Anchor 修复重写该失败。
- Local KL/approx KL 已写入 Batch64 日志，但 early-stop/事务回滚尚未接入；`LOCAL_KL_CONTROL_INTEGRITY = NOT_PASSED`。
- 报告：`docs/PPO_INFERENCE_ACCELERATION_1_report.md`。

## Canonical 恢复状态（2026-12-13）

- `R.guard` 必须显式 Anchor；`anchor_0904_exact_t1.npz` 匹配 cand0904R1，`anchor_train_exact_t1.npz` 匹配 cand26c6M。
- `guard_batch256` 已实现，base0904 在 anchor_0904 下 7.77s vs Canonical 15.07s（1.94x），裁决一致；阈值附近回退 Canonical。
- Step0 批量仍不准入：selected max 3.24e-5 > 1e-5；生产 Step0 继续 Canonical。
- `ppo3_control` 事务快照包含 model/optimizer/torch/numpy/python RNG/policy digest，fixture 的 Local KL/Anchor 回滚已通过；真实 AdamW 回滚和每 8 次检查尚未验收。
- 当前 Canonical Trainer 仅 PARTIAL，尚不能恢复正式 PPO；Batch64 路线 CLOSED_DEFERRED。
- 报告：`docs/PPO_CANONICAL_RECOVERY_1_report.md`。

## Canonical 最终恢复（2026-12-13）

- 4 次真实 Canonical 更新已完成：2 accepted、2 注入回滚；temp optimizer 28/28 用尽。
- 真实 Local KL/Guard 先测量后注入；拒绝后模型参数恢复。
- 仍缺每步 checkpoint、Optimizer state、policy version、RNG 的完整持久化/恢复证据，`TRANSACTION_ROLLBACK_REAL=PARTIAL`。
- `CANONICAL_TRAINER_READINESS=PARTIAL`；不能标记 PASS，不能启动正式 PPO。
- 报告：`docs/PPO_CANONICAL_FINAL_RECOVERY_report.md`。

## 生产持久化与条件启动（2026-12-13）

- 新增 `dev/ppo3_persistence.py`：model/optimizer/policy/RNG/Anchor/日志元数据原子事务保存；optimizer hash 覆盖 param_groups/step/exp_avg/exp_avg_sq。
- 零 optimizer fixtures 通过：正常保存/加载、非空 optimizer、RNG/policy 恢复、缺失/损坏/重复事务、错误 Anchor、pre/post 持久化硬门控。
- 生产 train_logs 尚未接入持久化 schema；真实 Optimizer 持久化仍未验证（temp optimizer 28/28）。
- `CANONICAL_TRAINER_READINESS=PARTIAL`；不得标记 PASS。
- 下一轮 Detached PPO 设计：`docs/PPO_DETACHED_CONFIRMATORY_PROTOCOL.json`，3 seeds ×400 训练 + 3×2400 评估，需人工授权，未启动。
- 报告：`docs/PPO_PRODUCTION_PERSISTENCE_FINALIZATION_report.md`。

## Detached 多种子最终协议（2026-12-13，未启动）

- 正式设计：3 seeds ×400 games Detached PPO；Canonical Batch1/Step0；batch256 Guard；Mixed Opponents。
- 原 8400 局方案对 +3pp 功效不足（2400 pairs，MDE≈6.86pp）；修订硬上限 **39400 局**（1200 train + 37620 eval + 580 reserve），Optimizer attempt cap 600。
- 评估 Panel 仍是固定诊断 Panel，仅 f5f8E 完整资格；不能宣称独立/泛化。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_FINAL_PROTOCOL.json`、`..._POWER_REPORT.md`、`..._LAUNCH_PLAN.md`。
- 该实验未授权、未启动；新增游戏/optimizer 均为 0。

## 多种子功效重审（2026-12-13，未启动）

- 1.438 是 reward(-1/1) 配对差样本方差；换算 score(0/1) 后 A=0.3595，Detached B=0.4056。不是 seed 方差，也不是聚类设计效应。
- 原 8400 局（2400 deterministic pairs）对 +3pp 仅约 64% 功效，不足。
- 修订推荐 B：10000 局 = 1200 train + 7200 deterministic (3600 pairs) + 1440 stochastic + 160 reserve；var=.4056 时 +3pp 功效≈0.807。
- 保守 var=1 需约 22368 局；39400 局原方案对固定 Panel +3pp 不必要。
- Panel 仍为固定诊断 Panel，不能宣称独立/泛化；三个固定 seed 不支持 seed 总体外推。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_POWER_AUDIT.md`、`..._BUDGET_COMPARISON.md`、`..._REVISED_PROTOCOL.json`。
- 实验未授权、未启动；新增游戏/optimizer 0，remote OFF。

## Detached 多种子正式实验阻塞（2026-12-13）

- 方案 B 已人工批准：10000 局、600 formal optimizer attempts；但未启动。
- G0 未通过：持久化/train_logs 尚未接入实际 `R.step` 生产入口，现有 tests 仅为模块 fixture。
- 远端费用授权不明确，remote 保持 OFF；本地吞吐不足以替代 10000 局正式任务。
- 预算账本：games 0/10000，formal optimizer 0/600，temp 28/28，pilot reserve 11 未用。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_FINAL_REPORT.md`。

## G0 完成与 G1 费用门（2026-12-13）

- `dev/production_trainer.py` 已接入实际 `R.step` + `ppo3_persistence` + train_logs + Ledger/RunAuth。
- G0 零 optimizer PASS：normal、Local KL/Anchor/双注入回滚、pre/post 持久化失败、损坏/缺失 log、重复 txn、并发预算（10/30）均通过。
- G0 是有限验收，不等于真实 optimizer G1；formal optimizer 仍 0/600。
- G1 受阻于远端费用授权（remote OFF，小时费用 NOT_MEASURED）。请求 32 CPU 最长 4 h 一次性授权；不申请更多游戏/optimizer。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_G0_REPORT.md`。

## G1 真实生产更新通过（2026-12-13）

- G1 真实远端 Canonical Batch1 + Detached + 事务持久化通过：accepted=true、optimizer_called=true、model changed、checkpoint load、train_logs 存在。
- formal optimizer 1/600；games 0/10000；remote OFF verified。
- G2 未启动：多 seed 的“采集→训练→事务→seed隔离”生产 harness 尚未实现；不得用旧训练脚本替代。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_G1_REPORT.md`。

## G2 本地预检（2026-12-13）

- `dev/multiseed_harness.py` 已实现 3 seeds 采集→训练→ProductionTrainer 事务路径；未真实执行。
- 零游戏/零 optimizer G2 预检 PASS：三 seed 独立 RNG/目录/事务、模型不变、预算 10/30、缺失 trace 与候选不足拒绝。
- G2 real 未启动；games 0/10000，formal optimizer 1/600，remote OFF。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_G2_PRECHECK.md`。

## Detached 多种子 G2 早停（2026-12-13）

- G2 seed20261213 iter0 真实训练 78 次更新后在 epoch1 Local KL=0.01119>0.01，事务回滚并停止 iteration。
- 未产生合法候选；G3–G5 未启动；不能据此评价算法。
- 预算：games 200/10000，formal optimizer 79/600，temp 28/28，Pilot reserve 11 未用。
- remote OFF verified；报告：`docs/PPO_DETACHED_MULTISEED_1_FINAL_REPORT.md`。
- 不自动重启、不调 LR/阈值；继续需人工新合同或授权。

## G2 Local KL 停止与恢复分析（2026-12-13）

- seed20261213 iter0 在 78 次更新后 Local KL=0.01119>0.01；事务回滚，模型/optimizer 恢复。
- 关键问题：ProductionTrainer 将整个 iteration 当单一事务组，未按每8次更新检查/回滚；这是控制粒度错误。
- 200 局轨迹仍有效，未产生 accepted 候选；games 200/10000，formal optimizer 79/600，temp 28/28。
- 恢复建议：实现 8-update 组级事务，复用现有 200 局；不重采、不调 LR/阈值。详见 `docs/PPO_DETACHED_MULTISEED_1_RECOVERY_REPORT.md`。
- remote OFF verified；G3–G5 未启动。

## G2 组级事务修复（2026-12-13）

- 78 updates 的组级调度 fixture PASS：10 groups、epoch/iteration 尾组、first/middle/last local KL 只回滚当前组。
- 200 局轨迹审计 PASS：200 terminal、9806 M/raw、seat 100/100、对手 50/40/40/30/40；失败训练已回滚 base。
- 实际 ProductionTrainer 仍是 iteration 级事务，组级 controller 未接入；G2 未恢复，G3–G5 未启动。
- 预算：games 200/10000，formal optimizer 79/600，temp 28/28；remote OFF。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_GROUP_TRANSACTION_REPORT.md`。

## 3-seed 并行 harness（2026-12-13）

- 新增 `dev/multiseed_harness_parallel.py`：3 个独立进程，每进程 torch 1 thread；非单进程多线程。
- 这不改变数值路径；仍需每个 seed 独立 RNG/目录/事务。
- 采集 worker 总数需按机器分配，避免 3×28 过订阅；本地建议每 seed 3–4 workers。
- G2 仍被 8-update 组级事务阻塞；并行 harness 未执行真实训练。

## 采集目录生命周期硬规则（2026-12-13）

- 每次新采集开始前，必须先处理上一次采集目录：归档到 `/mnt/d/kaggle/kaggle-archive/` 或删除；禁止在旧目录上 append。
- 每次采集必须有全新的 iteration/data 目录；`trace.jsonl` 不得复用/追加旧内容。
- 采集结束先做逐局 raw 完整性校验（trace decision 的 `actor_local_index` 必须对应 raw npz），再允许 `R.load`/训练。
- 失败采集必须隔离并计入预算，不得拼接旧轨迹或修改 old_logprob。
- Collector 启动前必须通过 Canonical Manifest 预检（model/optimizer/policy/RNG/anchor/seed/iteration/txn）。
- 本次 seed2 事故根因：`trace1.jsonl` 跨采集 append，trace 29569 vs raw 9655；修复为 per-game trace 重建。

## Detached 多种子最终结果（2026-12-13）

- G4 8640 局完成，0 错误：确定性 7200 局/3600 pairs，随机 1440 局/720 pairs。
- 主要确定性 D=+1.31pp，95% CI [−0.70,+3.31]pp：不显著、未达 +3pp。
- 随机策略 D=−5.69pp，95% CI [−10.32,−1.07]pp：显著负向，方向不一致。
- 三个 seed 的确定性 CI 均跨 0；固定诊断 Panel，不能宣称独立泛化或 seed 总体外推。
- 预算：games 1800/10600，formal optimizer 535/600，temp 28/28；remote OFF。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_FINAL_COMPLETION_REPORT.md`。
- 不启动 PPO-3C，不部署。

## Research Reset V（2026-12-13）

- PPO-DETACHED-MULTISEED-1 关闭：deterministic +1.31pp CI [−0.70,+3.31]；stochastic −5.69pp CI [−10.32,−1.07]。
- `POSITIVE_EFFECT_NOT_ESTABLISHED`、`+3PP_EFFECT_NOT_EXCLUDED`、`DETACHED_SUPERIORITY_NOT_ESTABLISHED`、`CURRENT_CONFIGURATION_CLOSED`、`DEPLOYMENT_HOLD`。
- 机制归因：H1/H2/H3 UNIDENTIFIED；H4 限制存在但非“过度”结论；H5 观察支持；H6 抽样不确定性支持。
- 不重复当前 200局×2 iteration 配置；不追加游戏/optimizer/eval；remote OFF。
- 报告：`docs/PPO_DETACHED_MULTISEED_1_FINAL_AUDIT.md`、`docs/PPO_RESEARCH_RESET_V.md`、`docs/PPO_MECHANISM_ATTRIBUTION_V1.md`、`docs/别再试记录.md`。

## PPO-DIAG-1/2 离线诊断（2026-12-13）

- DIAG-1 固定样本 2885 decisions / 60 games：Top1 flip 3.99%，非Top1质量 Δ+0.00078，KL mean 0.01127；H1 有限样本下 NOT_SUPPORTED。
- DIAG-2 仅用 train_logs：Value EV .65–.69，Value MSE .14–.16；无 per-decision MAE、GAE-MC 一致性，H2 UNIDENTIFIED。
- 正式裁决不变：deterministic +1.31pp CI [−0.70,+3.31]；stochastic −5.69pp CI [−10.32,−1.07]。
- 预算：games 1800/10600，formal optimizer 535/600（433 accepted +102 rolled），temp 28/28；remote OFF。
- 报告：`docs/PPO_DIAG_1_ACTION_PROBABILITY_REPORT.md`、`docs/PPO_DIAG_2_CRITIC_ADVANTAGE_REPORT.md`、`docs/PPO_DIAG_NEXT_RESEARCH_DECISION.md`。
- 维持 HOLD_RESEARCH；不启动新训练/PPO-3C/部署。

## PPO-DIAG-1/2 最终关闭（2026-12-13）

- PPO-DIAG-1/2 CLOSED；Detached PPO 配置保持 CLOSED；HOLD_RESEARCH。
- DIAG-1 样本口径：每 seed 20 局；iter0/iter1 = 43/17 局，2127/758 decisions；seed2 新合法 iter1 未入归档样本。
- `GLOBAL_NON_TOP1_MASS_INCREASE = NOT_SUPPORTED_ON_AUDITED_SAMPLE`。
- `NON_TOP1_ACTION_QUALITY_DEGRADATION = UNIDENTIFIED`。
- Critic 拟合 ≠ Advantage 质量；Advantage std 不是质量证据；风险控制限制 ≠ 实战提升限制。
- 未来训练准入必须记录 per-decision 概率/Value/GAE/动作语义/阶段/终局；当前不授权补采。
- new games 0, new optimizer 0, remote OFF, PPO-3C NOT_STARTED, deployment HOLD。

## TACTICAL-SEARCH-0（2026-12-13）

- 裁决 `B. HOLD_ENGINE_CAPABILITY`；不重启 SearchBegin 完整价值路线、Search Teacher、beam/top-K value search。
- 当前生产 `SearchAgent(cfg=None)` 纯 policy；搜索代码存在但未启用。
- SearchBegin 需猜测 hidden arrays；无精确 clone/branch/rollback；live 搜索历史上污染引擎；hidden/RNG 安全未证明。
- IR13B 条件验证器 `reachability=NOT_CLAIMED`；IR11D T1/T2 0/18、0/1。
- 仅允许未来另行授权“纯离线、零 engine 的 T2/T3 条件验证器 fixture”；当前不启动。
- 报告：`docs/TACTICAL_SEARCH_0_FEASIBILITY_REPORT.md`。
- new games 0, continuation 0, optimizer 0, remote OFF, PPO-3C NOT_STARTED, deployment HOLD。

## EXISTING-MODEL-UTILIZATION（2026-12-13）

- 裁决 `DUPLICATES_CLOSED_ROUTE`；不启动模型选择/路由/集成/替换实验。
- 15×17 是 `(own deck, opp deck, own driver, opp driver)` 表，不是全局强度排名；15×17 inventory 255 cells / 41 unique non-init models。
- router 已实测：cov .70/m .10 首次命中 96%，但 slowking 23% / abra 12% 识别率，且无 ≥5pp 专家。
- Mixed League 是训练对手池，不是推理集成；对手 deck 开局不可知。
- 仅 f5f8 行 +10.5pp；26c6 +1.7、7e39 +0.1、2617 −2.8、e1d7 +1.3、9d6e +2.1。
- 报告：`docs/EXISTING_MODEL_UTILIZATION_AUDIT.md`。
- new games 0, continuation 0, optimizer 0, remote OFF, PPO-3C NOT_STARTED, deployment HOLD。

## MODEL-FUSION-0（2026-12-13）

- 裁决 `C. HOLD_INSUFFICIENT_COMPLEMENTARITY`；不生成融合权重、不做新推理。
- 三 Detached 候选同架构同 base：127 keys、5,001,164 params，仅 ARCHITECTURE_COMPATIBLE；无同状态动作概率/分歧/3-way 配对。
- 历史 SWA 有一次正结果（A2 +6.8pp）但后续不稳健；跨 run 平均 +0.4pp；`p3_c2_SWA` 权重/17格日志存在但缺 agent dir、生成记录和同口径基线。
- 报告：`docs/MODEL_FUSION_0_AUDIT.md`。
- new games 0, continuation 0, optimizer 0, inference 0, remote OFF, PPO-3C NOT_STARTED, deployment HOLD。

## 项目研究冻结（2026-12-13）

- `PROJECT_RESEARCH_STATUS = HOLD_RESEARCH`；`AUTOMATIC_NEXT_EXPERIMENT = DISABLED`。
- MODEL-FUSION-0 CLOSED，保持 `C. HOLD_INSUFFICIENT_COMPLEMENTARITY`。
- Base→Candidate 参数插值是正式历史路线（P5-R1 / Phase6 / R1-1-TXN / P6-T1-I01），不得写成未发现。
- 三 Detached 候选有共同 Base 初始化；仅 `COMMON_INITIALIZATION` + architecture/parameter-space alignment，不证明 common basin 或融合性能。
- 不自动开启新可行性审计/训练/推理/评估。重启需 A 新监督/数据、B 安全精确状态分支、C 可复现机制缺陷、D 同卡组错误互补证据之一，并另行授权。
- new games 0, continuation 0, optimizer 0, inference 0, remote OFF, PPO-3C NOT_STARTED, deployment HOLD。

## PTCG-NEXTGEN（2026-12-13）

- `PTCG_NEXTGEN = PHASE_0_RESEARCH_ONLY`；NEXTGEN-0R 裁决 `READY_FOR_NEXTGEN_1A_LAUNCH_REVIEW`（仅 128 局资格验证，未授权）。
- 现有模型是 `PTCGTransformer`（d=256, 4 layers, 127 keys, 5,001,164 params）已有 token/entity/action 交互；不是 MLP。
- 拟议 Entity-Action 架构与现有模型大量重叠；唯一优先方案 A：现有架构加 Q 头（+1–2万参数，1× 推理）。
- 正常对局 Top1/Top2 随机干预安全原理可行，但需新生产 logger；`ACTION_VALUE_ESTIMAND = TOP1_VS_TOP2_ATE`，不是完整 Q。
- phase0a 300 局外部资格率 100%（cand26c6M）；cand0904R1 仍 GAME_LEVEL_ELIGIBILITY_NOT_ESTABLISHED。3pp r=1.0 约 8.7k / r=.30 约 29k starts；5pp ~3.1k。
- 不启动 NEXTGEN-1；new games 0, optimizer 0, inference 0, remote OFF, PPO-3C NOT_STARTED, deployment HOLD。
- 文档：`docs/PTCG_NEXTGEN_ROADMAP.md`、`docs/PTCG_NEXTGEN_0_REPORT.md`、`docs/PTCG_NEXTGEN_1_PROPOSED_PROTOCOL.json`。

## PTCG-NEXTGEN-1A（2026-12-13）

- 1A PASS：128/128 games，0 errors；128/128 eligible；128 interventions；5299/5299 model-controlled raw；128/128 terminal。
- Top1/Top2 assignment 74/54；first eligible turn 1=64 / 2=64；actual first 64/64；storage 31.8 MiB；wall 205.6 s。
- `NEXTGEN_1A_PASS_READY_FOR_1B_REVIEW`；不证明 Q/战力。
- 1B 未授权；拟议 3,140 screen + 3,140 independent + 2,442 reserve = 8,722 randomized；不自动启动。
- 1A 日志的 `assignment` 字符串缺失，但可由 assigned/top1/top2 无歧义重建；runner 已补字段供未来使用。
- new games 128/128 used；no more within this authorization；optimizer 0；remote OFF。

## PTCG-NEXTGEN-1B-A（2026-12-13）

- 1B-A 完成：3136/3136 games, 0 errors, 3136 eligible/interventions, 152,722 model-controlled raw。
- Train/val/test 2192/464/480；Q 头只训练独立头，原模型冻结。
- Q val MSE .23120；no-action .21919；V .21957；validation Q rule gain −0.00216。
- internal test Q gain +0.00417 CI [−0.0264,+0.0347]，coverage 11.67%；margin rule −0.00417。
- 裁决 `C. Q_INCREMENTAL_RULE_VALUE_NOT_SUPPORTED`；1B-B NOT_AUTHORIZED；不追加样本。
- 报告：`docs/PTCG_NEXTGEN_1B_A_REPORT.md`、`docs/PTCG_NEXTGEN_1B_B_PROPOSED_PROTOCOL.json`。
- new games 3136/3140；optimizer head-only；remote OFF；original weights UNCHANGED；deployment HOLD。

## PTCG-NEXTGEN-1B-A 关闭（2026-12-13）

- `NEXTGEN_1B_A = CLOSED_SCREEN_NEGATIVE`；`NEXTGEN_1B_B = NOT_AUTHORIZED`。
- 3136 unique gid/seed；assignment Top1 1645 / Top2 1491；binom p=.00628；分配可从 seed 100% 重建；无重复/后筛除。
- `RANDOMIZATION_IMPLEMENTATION_STATUS = PASS_WITH_SAMPLING_IMBALANCE`；不删除样本、不重分配。
- 1B-A 缺失归档：learning curves NOT_COMPUTED、feature cache NOT_SAVED、Q checkpoints NOT_SAVED、CPU/RSS NOT_MEASURED。
- Q 未建立增量预测/规则收益；不能解释为动作价值信息不存在。内部测试已永久开启。
- 不追加训练、不扩大 Q 头、不调阈值、不重开 1B-B；action-value 一般可行性 UNRESOLVED。

## 实验产物持久化规范（永久，2026-12-13）

未来所有训练实验必须满足以下产物完整性要求；完成门槛不能只看训练结果 JSON。

1. 必须保存实际训练完成的 checkpoint 及每个 checkpoint 的 SHA256；不得只保存内存权重、损失曲线或结果摘要。
2. 必须保存训练配置、随机种子、数据划分 manifest、预处理参数和候选选择记录；候选选择过程必须可追溯到预注册规则。
3. 预注册要求的学习曲线（如 25%/50%/100%）必须实际计算并归档；未计算则明确标记 `PROTOCOL_EXECUTION_INCOMPLETE`。
4. 特征缓存必须保存，或提供经过验证的可重建路径（含输入状态、模型 hash、特征维度、版本和校验）。
5. 必须记录实际 wall time、CPU time、峰值内存和资源消耗；无法可靠测量时必须标记 `NOT_MEASURED`，不得留空冒充已完成。
6. 实验完成前必须执行产物完整性检查：checkpoint/hash、配置、划分、学习曲线、特征缓存、资源记录、日志和预算 ledger 全部可核验。
7. 不得为补齐历史缺失资产而擅自重新训练、新增对局或新增推理；历史缺失明确保留为缺口。

### 适用范围与既有记录

- 本规范自 2026-12-13 起适用于所有新训练/学习实验。
- NEXTGEN-1B-A 的历史缺口按此规范标记：learning curves `NOT_COMPUTED`、feature cache `NOT_SAVED`、Q/V checkpoints `NOT_SAVED`、CPU/RSS `NOT_MEASURED`；不追溯补做。
- NEXTGEN-1B-A 的裁决保持 `CLOSED_SCREEN_NEGATIVE`，但其“完整完成”声明受上述缺口限制。
- NEXTGEN_1B_B = NOT_AUTHORIZED。
- HOLD_RESEARCH = ACTIVE；AUTOMATIC_NEXT_EXPERIMENT = DISABLED。
- deployment = HOLD；remote = OFF。
- 新增对局 = 0；新增推理 = 0；新增 Optimizer 更新 = 0；新增 continuation = 0。

## SLOWKING-MASTERY-0（2026-12-13）

- `SLOWKING_MASTERY = PHASE_0_ONLY`；裁决 `A. READY_FOR_TARGETED_DEFECT_REPAIR_REVIEW`，仅限隔离信息编码修复审查。
- `PRODUCTION_ENGINE_IDENTITY_STATUS = HASH_VERIFIED`；`COMPETITION_ENGINE_ALIGNMENT_STATUS = NOT_IDENTIFIABLE`。
- `BOOMERANG_RUNTIME_STATUS = FIXTURE_NOT_AVAILABLE`；0 confirmed engine defect；B01–B07 未伪造。
- `ENCODER_INFORMATION_STATUS = PARTIAL`；确认缺陷 `D-SM0-C03-TOP-IDENTITY`：`top_ids` 有顶牌，但 Encoder 只写 4 个 flag，不写顶牌/攻击身份或 Ciphermaniac 顺序。
- `TURN_FUNCTIONAL_STATE_STATUS`、`ATTACK_CONSEQUENCE_STATUS`、`ATTACKER_LIFECYCLE_TRACKING_STATUS` 均有隔离实现/合成测试；`ATTACK_REACHABILITY_STATUS = NOT_CLAIMED`。
- `FIRST_REPAIR_TARGET = C03_TOP_CARD_IDENTITY_AND_ORDER`；修复必须走隔离 encoder v2 + compatibility review，不改生产。
- new games 0, continuation 0, optimizer 0, model forward 0, remote OFF, deployment HOLD。
- 文档：`docs/SLOWKING_MASTERY_ROADMAP.md`、`docs/SLOWKING_MASTERY_0_REPORT.md`、`docs/SLOWKING_MASTERY_DEFECT_REGISTRY.json`、`docs/SLOWKING_MASTERY_NEXT_PROPOSED_PROTOCOL.json`。

## SLOWKING-MASTERY-0R-R1（2026-12-13）

- `SM-0R-R1 = C. PRIORITIZE_EXISTING_KT01_REVIEW`；不优先第二张编码。
- 13 known-top = `IR10D-B-9-000` 单局 qualification（13/176），不是 800 局；`GAME_LEVEL_EXPOSURE` 不可由 13 推率。
- 800 局只有 KT01 B/D 有 top instrumentation：B known 943、D known 1005；Base A/C 无 instrumentation。
- phase0a 100 局：K0 5235、K1 636、K5 1279、K6 404；K2–K4/K7 无 tracker 不能观察。
- `SECOND_TOP_INDEPENDENT_EXPOSURE = NOT_IDENTIFIABLE`；不得用第一张消耗后第二张变成第一张来冒充新增收益。
- IR10-KT01 checkpoint `7e6ac2...` 可复用；不重训、不部署；转向审查 exact/masked 与攻击执行。
- new games 0, model forward 0, optimizer 0, remote OFF。

## SLOWKING-MASTERY-KT01-1（2026-12-13）

- `SM-KT01-1 = B. POLICY_CHANGE_ESTABLISHED_QUALITY_UNKNOWN`。
- IR10-KT01 exact vs masked：1,921 known +512 unknown；B→C 239 changes (12.44%)，unknown 0；A/B 0。
- Phase：Seek 69、Switch 59、Other 44、Post-Seek 33、Energy 19、End 11、Evolve 4；`SEEK_DOMINANCE = NOT_DOMINATED`。
- Functional quality UNOBSERVABLE；gameplay benefit NOT_ESTABLISHED；不得宣称战力提升。
- 4-thread repeat drift 1.7166e-5 > 1e-5；结构单变量通过、数值资格 PARTIAL；不得事后放宽。
- forward state-equivalents 7,699/8,192；new games 0；optimizer 0；remote OFF。
- 下一阶段仅拟议 exact-vs-masked 独立验证（2,400 局），未授权。

## SLOWKING-MASTERY-KT01-2（2026-12-13）

- `SM-KT01-2 = D. INTEGRITY_FAILURE`；正式 0/4,800，canary 0/32。
- 阻塞根因：`ApiBattleStart` 用 `std::random_device` 生成 seed；Python 无 battle seed/paired initial-state API。
- 不用未配对对局替代；不伪造配对。
- G0 3,472/4,096 state-equivalents；A/B=0、unknown B/C=0；C repeat 1.7166e-5 > 1e-5，`NUMERICAL_QUALIFICATION=NOT_PASSED`。
- 下一阶段先解决 Engine seed/配对初始状态；不训练、不部署、不启动新对局。

## SLOWKING-MASTERY-KT01-2R（2026-12-13）

- `SM-KT01-2R = A. READY_FOR_UNPAIRED_VALIDATION_REVIEW`；`SM-KT01-2U = PROPOSED_ONLY`。
- Engine `ApiBattleStart` 使用 `std::random_device`；无 seed/snapshot；shared-initial pairing 不可实现。
- Strict same-shape numeric：A/B=0、unknown B/C=0、C repeat=0、cross-process=0、Top1 stable=1.0；`NUMERICAL=PASS_STRICT_SAME_SHAPE`。
- 不宣称 cross-batch/cross-thread equivalence；原 239 动作改变未在 2R 重放。
- 2U 设计：2,400 exact +2,400 masked、16 cells、独立样本 bootstrap、不共享初始状态；未授权。
- new games 0；battle_start 0；optimizer 0；SearchBegin 0；remote OFF。

## SLOWKING-MASTERY-KT01-2U（2026-12-13）

- `SM-KT01-2U = D. INTEGRITY_FAILURE`；canary 32/32 失败，formal 0/4,800。
- 根因：`TopSearchAgent.act` 返回裸 action，`R.one` 期望 `(action, record)`。
- 32 次启动计入 4,832 预算；不自动补跑；不在同一预算内重跑。
- 代码契约已修，未重跑；新 canary 需要新预算。
- 不训练、不部署、不启动 ORDERED_TOP_TWO。

## SLOWKING-MASTERY-KT01-2U-R1（2026-12-13）

- `SM-KT01-2U-R1 = COMPLETED_WITH_6_INVALID`；裁决 `B. INCONCLUSIVE`。
- Canary 32/32；debug 2/2；formal 4,800 started / 4,794 valid；6 deccap（B/C 各3），不补跑。
- C_exact 0.86838；B_masked 0.86608；C−B +0.23pp；95% CI [−1.23,+1.73]pp。
- `TARGET_POINT_MET=false`；`TARGET_MINIMUM_ESTABLISHED=false`；不部署、不追加、不训练。
- 本地 16 workers，formal wall 1,262s，storage 250MB；CPU/RSS NOT_MEASURED。

## SLOWKING-MASTERY-KT01-2U-R1 完整性复核（2026-12-13）

- `SM-KT01-2U-R1 = INVALID_EXECUTION_ERROR`；原 INCONCLUSIVE 报告保留但不得作为正式结论。
- seat=1 2,397/2,397 全胜；winner mapping PASS；根因是 `Opp` 复用时 `deck_request` 不重置 `SearchAgent.tracker`。
- `HISTORICAL_ARTIFACT_PRESERVATION=FAIL_PARTIAL_OVERWRITE`：R1 覆盖了历史 manifest/canary/ledger。
- 不重跑；修复 `Opp` reset 后需要新实验 ID、新 canary、新预算。
- 当前 `DEPLOYMENT=HOLD`、`REMOTE=OFF`、`ORDERED_TOP_TWO=HOLD`。

## 生产 Runner 集成测试规范（永久，2026-12-13）

任何新模型包装器、策略模块、评价 runner 或动作接口适配器，在批量 canary 前必须：

1. 完成 action/submitted/control_path/old_logprob/x/mask/p/legal/value/r/g 的字段契约审查。
2. 实际调用生产 `runner.act`，不能只测 `forward_policy` 或替身。
3. 下游 trace、top log、JSON 序列化测试。
4. 原子预算与 ledger 测试。
5. 至少一局真实端到端验证；同一 worker 连续多局。
6. 双方显式 `reset_game`：`InfoTracker/top_ids/top_hand/serial/history/forced_run/_top_vec/logs` 全部重置。
7. 故意污染 Tracker 的负向 fixture，必须能复现污染并被 reset 修复。
8. 模型控制归属检查：learner/opponent 实际控制正确 physical player。
9. 实验目录独占创建；已存在默认拒绝，禁止覆盖 manifest/ledger/协议/原始结果。
10. 启动前断言子预算：`len(DEBUG)<=32`、`len(CANARY)<=32`、`len(FORMAL)<=4800`、总计<=授权。
11. 运行期间监控 reset/控制归属/唯一 game_id/非法动作/terminal；确定性公共错误全局 fail-fast。
12. 可覆盖历史资产的实验必须使用新目录；历史缺失不得伪造。

Canary 正常结束不能单独证明评价正确。共享 `Opp` 包装器的历史实验已登记为潜在受影响范围。

## SLOWKING-MASTERY-KT01-2U-R2（2026-12-13）

- `SM-KT01-2U-R2 = HOLD_ENGINEERING_RELIABILITY`；正式统计未开始。
- `ResetOpp` 修复观测有效：debug seat1 5/32 胜，canary seat1 6/16 胜，R1 的 2397/2397 全胜异常不再出现。
- 但 debug 实际 64 局（授权32）——预算合同违反；canary32、formal 启动60但无 results。
- new starts 156；global 5022；不补跑、不统计、不启动 R3。
- 新目录 `sm2u_r2`；历史 `sm2u` 未覆盖。

## EVAL-INFRA-RESET-0（2026-12-13）

- 公共入口：`dev/eval_infra/contracts.py`（BudgetController/GameSession/AgentSession/RunnerContract）、`dev/eval_infra/preflight.py`。
- `BudgetController`：debug/canary/formal/total/forward/optimizer 子预算；RESERVE≠STARTED；文件锁+线程锁；重复 task/超限拒绝；无 refund；全局累计。
- `GameSession`：双方显式 reset_game；清 Tracker/top/hand/serial/forced_run/_top_vec/logs。
- 启动前必须跑 preflight；任务数 64>32、目录已存在、未验证 paired、裸 action 均拒绝。
- F01–F10 测试真实执行并保存 `data/eval_infra/test_results.json`，全 PASS。
- 仅静态/模拟/故障注入资格；真实 Engine/多 worker/真实 terminal/resume/canary 尚未验证。
- `EVAL-INFRA-RESET-0 = A. READY_FOR_RUNTIME_QUALIFICATION_REVIEW`；不宣称真实运行资格。

## EVAL-INFRA-QUALIFICATION-1（2026-12-13）

- `EVAL-INFRA-QUALIFICATION-1 = B. HOLD_RUNTIME_INTEGRITY`；`EVAL-INFRA-V1=NOT_ISSUED`。
- Preflight/F01–F10 通过，但真实 base 8 局在 `NormalAgent` 缺少 `act` 处失败；8 次 battle_start、0 有效结果。
- new starts 8/64；global 5,030/5,086；不回退、不补跑。
- `NormalAgent.act` 已修，未做真实重跑；下一轮必须新预算最小回归。
- 不启动 R3/模型研究/部署。

## EVAL-INFRA-QUALIFICATION-1R（2026-12-13）

- `EVAL-INFRA-V1 = RUNTIME_QUALIFIED`；覆盖 NormalAgent、TopSearchAgent masked/exact、R.one、固定四对手、seat/first 四格、本地 1–4 worker。
- 真实 48 局：regression4/base4/adapter16/multi24（8 受控中断）；40 有效终局、first==planned 40/40、四格各10。
- 新增 48/56；全局 5,078/5,086；reserve 0/8；无 optimizer/SearchBegin/remote。
- 额外预算请求 Engine 前拒绝；重复 resume/start 拒绝。
- 不覆盖 Bo3、PPO、SearchBegin、SIGKILL 恢复、真实断点续跑；CPU/RSS/wall NOT_MEASURED。
- 公共核心变化后必须重新取得影响范围资格；未来实验引用 V1 hash。

## RESEARCH-RESTART-0（2026-12-13）

- `EVAL-INFRA-V1 = RUNTIME_QUALIFIED_WITHIN_FROZEN_SCOPE`；新增 `EVAL_INFRA_V1_ARCHIVE_ADDENDUM.md` 修正终局计数与依赖 hash。
- 统计仅 `SCORE_MAPPING/PAIRED_GUARD=VERIFIED`；cell-equal/bootstrap/missing sensitivity 未在 V1 验证，不宣称完整统计资格。
- `RESEARCH-RESTART-0 = A. READY_FOR_TARGETED_TACTICAL_RESEARCH_REVIEW`。
- 候选 1：L3 Turn Functional Completion Audit（优先；基于 13,682 帧、attach 78.1%、73.6% 改打出）。
- 候选 2：L2 Immediate KO Audit（规则可验证；不复用 SearchBegin）。
- 0 games/forward/optimizer；不自动启动候选；KT01 R3 仍不授权。

## TACTICAL-AUDIT-1（2026-12-13）

- `C1 = C. POTENTIAL_OMISSIONS_ONLY`；`C2 = D. HOLD_INSUFFICIENT_OBSERVABILITY`；总体 `C`。
- IR05/IR10D 1,601 games / 122,467 driver decisions；END states 2,636（目标5,000，缺口2,364）。
- E1 308/2,636（257 games）：attach 74/197、evolve 220/248、attack 39/39；无 E2/E3。
- C2 20,072 attack eligible；伤害表缺失，KO evaluable 0。
- 自动复核100/100；无人工复核；不把 E1 当错误。
- 0 games/forward/optimizer；不启动修复/训练/部署。

## TACTICAL-AUDIT-1R（2026-12-13）

- `C1 = D. POTENTIAL_OMISSIONS_ONLY_CLOSE_HISTORICAL_ROUTE`；`C2 = E. HOLD_INSUFFICIENT_OBSERVABILITY`。
- 复算 74/197、220/248、39/39、640/640、308 E1/257 games；39/2,636=1.48%，不是漏杀率。
- 39 案例严格规则 0 deterministic KO；Eon Blade 200 vs HP160 为 UNVERIFIED candidate；无 certain win。
- AllAttack 1,755 / AllCard 1,431；2,000 样本 173 strict options / 26 option-level KO；无 prize 结算。
- 后果关联仅描述；Slowking 漏斗 NOT_COMPLETED。
- 0 games/forward/optimizer；0 repair candidates；不启动后续审计/训练/部署。

## SLOWKING-CAPABILITY-1（2026-12-13）

- `SLOWKING-CAPABILITY-1 = C. CAPABILITY_MEASURED_NO_VERIFIED_DEFECT`。
- 136 局（qualification8/formal128），0 errors；seat/first 四格各34；first==planned 136/136。
- M1 C（Slowking 134/136；进化313/736；首turn median5）。
- M2 D（attach693/2100；DK127/713；无局部损失证明）。
- M3/M5/M6 E；M4 C（Seek291/805）。
- new 136/144；global 5,214/5,222；reserve 0/8。
- V1 `contracts.py` 增加 qualification phase，未重新取得全量 V1 资格；必须保留为例外。
- 不启动训练/修复/实战评价/下一阶段。

## SLOWKING-CAPABILITY-1-CLOSE（2026-12-13，永久要求）

- 真实采集前必须检查诊断记录能否支持目标指标；不得以“对局成功/文件存在”作为诊断资格。
- 冻结依赖不兼容时，必须在真实运行前停止或使用已支持的合同；不得直接修改公共依赖后继续。
- `contracts.py` 已精确恢复 `d250aab…`；F01–F17 + preflight 通过；global 5,214 未重置。
- 136 局标记 `EXECUTED_ON_MODIFIED_DEPENDENCY`；不得追溯原始 V1 资格。
- 分母修正：736/2100/713/805 是 option/decision 级；回合级 309/634/209/306；不能相减当遗漏数。
- M1 C、M2 D、M3 E、M4 C、M5 E、M6 E；E1/E2/E3=0；repair=0。
- 不启动训练/修复/实战/下一阶段；reserve 已关闭。

## HISTORICAL-EVAL-RELIABILITY-1（2026-12-13）

- `HISTORICAL-EVAL-RELIABILITY-1 = A`；确认 E04 NEXTGEN-1A、E07 KT01-2U-R1 opponent 跨局状态泄漏；E08 预算违规。
- E01 PPO-FORMAL / E02 PPO-DETACHED 的 paired 统计无 Engine 初始状态资格；原 CI 不可按 paired 使用。
- 可恢复/待重算：E01/E02；未实际重算，不伪造 corrected CI。
- 关闭路线：PPO-FORMAL/DETACHED/NEXTGEN-1A 证据削弱；BC/P6/1B/Search 仍支持；KT01 证据不足。
- 模型：165 files / 98 unique；shortlist 1 = Detached seed20261213-0009，hash b705a1ab…，asset partial。
- 0 new games/forward；不自动重评/训练/部署。

## HISTORICAL-EVAL-RELIABILITY-1R（2026-12-13）

- `HISTORICAL-EVAL-RELIABILITY-1R = B`；E01/E02 已实际恢复，结论不变。
- E01 −0.227pp [−2.659,+2.250]；E02 +1.31pp [−0.694,+3.333]；per seed +0.83/+2.58/+0.50。
- Detached candidate 参数身份：22f013/7ccb/38dd；0009_after 与 seed0_candidate 参数相同，文件 hash 不同。
- 1A 污染确认；1B 每 task 新建 Opp，未复用 1A 数据；Q 负结果保留。
- MODEL-SELECT/Mixed League 未完成，UNVERIFIED；不能宣称历史排名仍可信或已失效。
- 短名单 V2 = 0；0 new games/forward；不重评/训练/部署。

## HISTORICAL-MODEL-RANKING-1（2026-12-13）

- `HISTORICAL-MODEL-RANKING-1 = B`；历史排名不是全局模型强度排名。
- PPO E01/E02 pair-cluster 与 independent crosscheck 均 INCONCLUSIVE；worker cluster NOT_IDENTIFIABLE。
- MODEL-SELECT-1：1500 局，每 task 新建 Opp，无共享污染；first_player 1500/1500=0，seat/first 混杂。
- 15×17 255 格：37 table-recoverable、87 unverified、131 init/missing、0 fully verified。
- Track B exploratory 2：cand9D6ER4 + 9d6e、candf5f8E + f5f8；不是已确认强模型。
- 0 new games；不自动筛选/训练/部署。

## EXISTING-MODEL-SCREENING-1（2026-12-13）

- `EXISTING-MODEL-SCREENING-1 = A`；固定四模型×四对手×四 seat/first；3,200 局，0 invalid。
- A 59.38%、B 25.94%、C 62.63%、D 50.75%；C−A +3.25pp CI [-1.38,+7.75]。
- C 满足探索性 SCREEN_POSITIVE，但 9D6 −23.0pp、3EAA −12.5pp，MATCHUP_RISK=true；D SCREEN_NEGATIVE。
- 每局新建 learner/Opp，reset both=1；actual seat/first 0 mismatch；worker cluster NOT_IDENTIFIABLE。
- 3,265 new battle_start；global 8,479/8,510；remote OFF；不训练/部署/自动确认。

