# 四个筛选 Agent 归档

日期：2026-12-14

这四个包对应 `EXISTING-MODEL-SCREENING-1` 的 A/B/C/D：

| key | agent | archive | model SHA256 |
|---|---|---|---|
| A | cand0904R1 | cand0904R1_agent.tar.gz | 4b5036ae… |
| B | cand26c6M | cand26c6M_agent.tar.gz | 9921a904… |
| C | cand9D6ER4 | cand9D6ER4_agent.tar.gz | 92593295… |
| D | candf5f8E | candf5f8E_agent.tar.gz | 5cbdea4f… |

## 恢复

在仓库根目录：

```bash
mkdir -p build/agents
tar -xzf artifacts/model_archives/cand0904R1_agent.tar.gz -C build/agents
tar -xzf artifacts/model_archives/cand26c6M_agent.tar.gz -C build/agents
tar -xzf artifacts/model_archives/cand9D6ER4_agent.tar.gz -C build/agents
tar -xzf artifacts/model_archives/candf5f8E_agent.tar.gz -C build/agents
```

归档内保留：

```text
model.pt
deck.csv
persistence_fixtures.json（若存在）
EN_Card_Data.csv / cg / data / main.py / ptcg / r2e_manifest.json
```

后六项是相对符号链接，指向 `build/port_plain/`；解压到 `build/agents/<name>/` 后即可解析。

## 校验

```bash
sha256sum -c artifacts/model_archives/SHA256SUMS
```

完整索引：

```text
artifacts/model_archives/manifest.json
```

每个归档的 `archive_sha256`、`model_sha256`、`deck_sha256` 均已记录。

## 说明

- 归档不复制 `build/port_plain` 的引擎/运行时；恢复需要仓库本身。
- 归档是这四个筛选 Agent 的独立快照，不替代历史 `build/agents/` 的其他模型。
- 原始筛选的逐局结果仍保留在 `data/existing_model_screening_1/run/work/`，未全部提交到 Git。
