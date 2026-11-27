#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""**模型登记簿（model registry）** —— 2026-11-27，为"每个卡组不止一个强模型"准备

问题：现在强模型的记录方式是散的 ——
  · 权重本体：`build/agents/<name>/`（138 个目录 / 37 副牌，gitignore）+ `models/ppo/*.bin`（118 个，gitignore）
  · 名字与卡组的映射：`tools/driver_registry.py`（手写代码）
  · 强度：`logs/meta/<name>_v2_s<seed>/vs_<cell>.json`（gitignore）
  · 选人：`docs/the-pockmon-battle-choice-strong.csv`（**一格一个驾驶员**）
⇒ 单格多强模型（evo loop 每轮 20 个候选）之后，这套记不住"谁是谁的儿子、什么配方、多少强度"。

方案：**append-only 的 JSONL 登记簿**（元数据入库，权重本体不入库，靠 sha256 校验完整性）：

    registry/models.jsonl      一行一个模型（git 跟踪，纯文本，几十 KB）
    decks/strong_roster.tsv    由 `export-strong` 生成：每副牌的强模型排行榜（可被选人逻辑读）

字段（每行）：
    id/name/deck/deck_md5        身份（id = "<卡组短名>/<模型名>"，如 "9d6e/cand9D6ER4"）
    agent_dir/pt/bin + *_md5     权重位置与完整性指纹（.bin 必须 18,205,408 B）
    kind                         init|chunk|swa|specialist|port|baseline|checkpoint
    lineage                      {round, lineage, parent, anchor} —— evo 轮次与父子关系（可重建族谱）
    recipe                       {init, lr, steps, seed, kl_coef, kl_anchor_mode, banks, league_pct}
    strength                     {bank:{wr,n,seed,banks}, panel:{tag,seeds,excl_7e39,per_cell}}
    gate                         {pp, passed, reason}
    status                       candidate|promoted|strong|retired|baseline
    created/commit/machine

用法
----
    ./tools/py tools/model_registry.py backfill          # 把现有 138 个 agent 全部登记（幂等）
    ./tools/py tools/model_registry.py list --deck 9d6e
    ./tools/py tools/model_registry.py rank --deck 9d6e --top 8
    ./tools/py tools/model_registry.py show 9d6e/cand9D6ER4
    ./tools/py tools/model_registry.py verify            # 校验权重指纹（发现坏/丢文件）
    ./tools/py tools/model_registry.py export-strong --top 4   # → decks/strong_roster.tsv

    # evo_loop 每评完一个候选就登记一条（工具内部已接好）：
    ./tools/py tools/model_registry.py add --json '{"name":"evo_r1_L0_c0","kind":"chunk",...}'
"""
import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
REG = "registry/models.jsonl"
PANEL_TS = "decks/testset_meta_real_v2.tsv"
EXCL_CELLS = {"ogerpon_7e39"}   # 该格是卡组结构问题，排强度时剔除（与 panel_rank 一致）
BIN_BYTES = 18205408


# ── 基础 ────────────────────────────────────────────────────────────────
def md5(path, n=1 << 22):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(n), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256(path, n=1 << 22):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(n), b""):
            h.update(chunk)
    return h.hexdigest()


def load():
    if not os.path.exists(REG):
        return []
    out = []
    for ln in open(REG, encoding="utf-8"):
        ln = ln.strip()
        if ln:
            out.append(json.loads(ln))
    return out


def append(rec):
    os.makedirs(os.path.dirname(REG), exist_ok=True)
    rec.setdefault("created", time.strftime("%Y-%m-%dT%H:%M:%S"))
    rec.setdefault("commit", _head())
    with open(REG, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")


def _head():
    try:
        return subprocess.run("git rev-parse --short HEAD", shell=True, capture_output=True,
                              text=True).stdout.strip() or "?"
    except Exception:
        return "?"


def deck_short(deck):
    return deck.rsplit("__", 1)[-1]


def deck_of_agent(agent_dir):
    """从 deck.csv 反查 pool_field 里的牌名（哈希匹配）。"""
    f = os.path.join(agent_dir, "deck.csv")
    if not os.path.isfile(f):
        return None, None
    h = md5(f)
    for p in glob.glob("decks/pool_field/*.csv"):
        if md5(p) == h:
            return os.path.basename(p)[:-4], h
    return None, h


def panel_stats(name, tag="v2"):
    """从 logs/meta/<name>_<tag>_s<seed>/ 汇总面板强度（剔除 7e39）。"""
    W = {}
    for ln in open(PANEL_TS, encoding="utf-8"):
        if ln.startswith("#") or not ln.strip():
            continue
        f = ln.rstrip("\n").split("\t")
        if f[0] != "tail_mix" and len(f) >= 5:
            W[f[0]] = float(f[4])
    seeds, per_cell, tot_w, acc = [], {}, 0.0, 0.0
    for d in sorted(glob.glob(f"logs/meta/{name}_{tag}_s*")):
        seed = d.rsplit("_s", 1)[-1]
        seeds.append(seed)
        for p in glob.glob(os.path.join(d, "vs_*.json")):
            cell = os.path.basename(p)[3:-5]
            if cell in EXCL_CELLS:
                continue
            try:
                o = json.load(open(p)).get("overall") or {}
            except (OSError, ValueError):
                continue
            v = o.get("score", o.get("mean"))
            if v is None:
                continue
            per_cell.setdefault(cell, []).append(float(v))
    for cell, vs in per_cell.items():
        w = W.get(cell, 0.0)
        tot_w += w
        acc += w * (sum(vs) / len(vs))
    if not tot_w:
        return None
    return dict(tag=tag, seeds=seeds, n_cells=len(per_cell),
                excl_7e39=round(acc / tot_w * 100, 2),
                per_cell={c: round(sum(v) / len(v) * 100, 1) for c, v in per_cell.items()})


def bank_stats(name):
    p = f"logs/evo/eval_{name}_bank.json"
    if not os.path.exists(p):
        return None
    try:
        o = (json.load(open(p)).get("overall") or {})
    except ValueError:
        return None
    v = o.get("score", o.get("mean"))
    if v is None:
        return None
    return dict(wr=round(float(v) * 100, 2), n=o.get("n"),
                ci=(o.get("ci_low"), o.get("ci_high")))


# ── 记录 ────────────────────────────────────────────────────────────────
def make_record(name, agent_dir=None, bin_path=None, kind="checkpoint", lineage=None,
                recipe=None, strength=None, gate=None, status="candidate", machine="",
                deck=None):
    dh = None
    if deck:
        for p in glob.glob("decks/pool_field/*.csv"):
            if os.path.basename(p)[:-4] == deck:
                dh = md5(p)
                break
    else:
        deck, dh = deck_of_agent(agent_dir) if agent_dir else (None, None)
    rec = dict(name=name, deck=deck, deck_md5=dh, kind=kind,
               agent_dir=agent_dir, status=status, machine=machine)
    if deck:
        rec["id"] = f"{deck_short(deck)}/{name}"
    else:
        rec["id"] = f"?/{name}"
    for key, p in (("pt", os.path.join(agent_dir, "model.pt") if agent_dir else None),
                   ("bin", bin_path)):
        if p and os.path.exists(p):
            rec[key] = p
            rec[key + "_md5"] = md5(p)
            rec[key + "_bytes"] = os.path.getsize(p)
    if lineage:
        rec["lineage"] = lineage
    if recipe:
        rec["recipe"] = recipe
    st = dict(strength or {})
    ps = panel_stats(name)
    if ps:
        st.setdefault("panel", ps)
    bs = bank_stats(name)
    if bs:
        st.setdefault("bank", bs)
    if st:
        rec["strength"] = st
    if gate:
        rec["gate"] = gate
    return rec


def upsert(rec):
    """同一个 id 只保留最新一条（append-only 文件里追加，读取时取最后一条）。"""
    append(rec)


# ── 命令 ────────────────────────────────────────────────────────────────
def cmd_add(a):
    payload = json.loads(a.json) if a.json else {}
    dry = getattr(a, "dry_run", False)
    name = payload.pop("name", None) or a.name
    assert name, "需要 name"
    agent_dir = payload.pop("agent_dir", f"build/agents/{name}")
    bin_path = payload.pop("bin", f"models/ppo/{name}.bin")
    if not os.path.exists(bin_path):
        bin_path = None
    rec = make_record(name, agent_dir if os.path.isdir(agent_dir) else None, bin_path,
                      deck=payload.pop("deck", None),
                      kind=payload.pop("kind", a.kind),
                      lineage=payload.pop("lineage", None),
                      recipe=payload.pop("recipe", None),
                      strength=payload.pop("strength", None),
                      gate=payload.pop("gate", None),
                      status=payload.pop("status", a.status),
                      machine=payload.pop("machine", ""))
    if payload:
        rec["extra"] = payload
    if dry:
        print("[dry] " + json.dumps(rec, ensure_ascii=False)[:300])
        return
    upsert(rec)
    print(f"✓ {rec['id']}  kind={rec['kind']}  {rec.get('bin') or rec.get('pt')}")


def cmd_backfill(a):
    seen = {r["id"] for r in latest()}
    n_new = 0
    for d in sorted(glob.glob("build/agents/*")):
        name = os.path.basename(d)
        if not os.path.isfile(os.path.join(d, "model.pt")):
            continue
        bin_path = f"models/ppo/{name}.bin"
        bin_path = bin_path if os.path.exists(bin_path) else None
        rec = make_record(name, d, bin_path, kind=a.kind or _guess_kind(name),
                          status="baseline" if name.startswith(("port", "init")) else "candidate")
        if rec["id"] in seen:
            continue
        seen.add(rec["id"])
        if a.dry_run:
            print(f"  [dry] {rec['id']}  kind={rec['kind']}")
        else:
            upsert(rec)
        n_new += 1
    print(f"{'[dry] ' if a.dry_run else ''}登记 {n_new} 条，累计 {len(latest())} 条 → {REG}")


def _guess_kind(name):
    low = name.lower()
    if low.startswith("port") or low.startswith("init"):
        return "port"
    if "swa" in low:
        return "swa"
    if "spec" in low or low.startswith(("p1_c", "p2_c", "p3_c", "p4_c")):
        return "specialist"
    return "checkpoint"


def latest():
    """同 id 取最后一条（append-only 语义）。"""
    out = {}
    for r in load():
        out[r["id"]] = r
    return list(out.values())


def metric(r, which):
    st = r.get("strength") or {}
    if which == "bank":
        b = st.get("bank") or {}
        return b.get("wr")
    p = st.get("panel") or {}
    return p.get("excl_7e39")


def cmd_list(a):
    rows = latest()
    if a.deck:
        rows = [r for r in rows if deck_short(r.get("deck") or "") == a.deck]
    if a.kind:
        rows = [r for r in rows if r.get("kind") == a.kind]
    if a.status:
        rows = [r for r in rows if r.get("status") == a.status]
    key = (lambda r: (metric(r, a.sort) or -1)) if a.sort in ("bank", "panel") else \
          (lambda r: r.get("created") or "")
    rows.sort(key=key, reverse=True)
    print(f"{'id':42s}{'kind':12s}{'bank%':>7s}{'panel%':>7s}{'格':>4s}  {'status':10s}")
    for r in rows[:a.top]:
        b, p = metric(r, "bank"), metric(r, "panel")
        ncell = ((r.get("strength") or {}).get("panel") or {}).get("n_cells", 0)
        print(f"{r['id']:42s}{r.get('kind',''):12s}"
              f"{(f'{b:.1f}' if b is not None else '-'):>7s}"
              f"{(f'{p:.1f}' if p is not None else '-'):>7s}{ncell:>4d}  {r.get('status',''):10s}")
    print(f"（{len(rows)} 条）")


def cmd_rank(a):
    rows = [r for r in latest() if deck_short(r.get("deck") or "") == a.deck]
    rows.sort(key=lambda r: -(metric(r, a.metric) or -1))
    rows = rows[:a.top]
    print(f"== {a.deck} 强模型排行（按 {a.metric}）")
    for k, r in enumerate(rows, 1):
        b, p = metric(r, "bank"), metric(r, "panel")
        ncell = ((r.get("strength") or {}).get("panel") or {}).get("n_cells", 0)
        print(f"  {k:2d}. {r['id']:44s} bank={b if b is not None else '-':>6} "
              f"panel={p if p is not None else '-':>6}（{ncell}格）  kind={r.get('kind')}")
    return None


def cmd_show(a):
    for r in latest():
        if r["id"] == a.key or r["name"] == a.key:
            print(json.dumps(r, ensure_ascii=False, indent=1, sort_keys=True))
            return 0
    print(f"✗ 没找到 {a.key}")
    return 1


def cmd_verify(a):
    bad = []
    for r in latest():
        for key in ("bin", "pt"):
            p = r.get(key)
            if not p:
                continue
            if not os.path.exists(p):
                bad.append((r["id"], key, "缺失"))
            elif r.get(key + "_md5") and md5(p) != r[key + "_md5"]:
                bad.append((r["id"], key, "md5 不符"))
            elif key == "bin" and os.path.getsize(p) != BIN_BYTES:
                bad.append((r["id"], key, f"大小 {os.path.getsize(p)}"))
    if bad:
        for x in bad:
            print(f"  ✗ {x[0]:44s}{x[1]} {x[2]}")
        print(f"{len(bad)} 条异常")
        return 1
    print(f"✅ {len(latest())} 条全部通过（权重存在 + 指纹一致）")
    return 0


def cmd_export_strong(a):
    """每副牌取前 N 名 → decks/strong_roster.tsv（单格多强模型的口径）。"""
    by = {}
    for r in latest():
        d = r.get("deck")
        if d:
            by.setdefault(d, []).append(r)
    out = ["# 由 tools/model_registry.py export-strong 生成；每副牌前 %d 个强模型" % a.top,
           "deck\trank\tid\tkind\tbank_wr\tpanel_excl_7e39\tpanel_cells\tstatus"]
    n = 0
    for d in sorted(by):
        rows = sorted(by[d], key=lambda r: -(metric(r, a.metric) or -1))[:a.top]
        for k, r in enumerate(rows, 1):
            b, p = metric(r, "bank"), metric(r, "panel")
            ncell = ((r.get("strength") or {}).get("panel") or {}).get("n_cells", 0)
            out.append("\t".join([d, str(k), r["id"], str(r.get("kind")),
                                  "" if b is None else f"{b:.1f}",
                                  "" if p is None else f"{p:.1f}",
                                  str(ncell), str(r.get("status"))]))
            n += 1
    open(a.out, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"✓ {n} 行 → {a.out}")


def main():
    ap = argparse.ArgumentParser(description="模型登记簿")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("add")
    p.add_argument("--name")
    p.add_argument("--json", default="", help="一段 JSON（可含 lineage/recipe/strength/gate）")
    p.add_argument("--kind", default="checkpoint")
    p.add_argument("--status", default="candidate")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("backfill")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--kind", default="")
    p.set_defaults(func=cmd_backfill)

    p = sub.add_parser("list")
    p.add_argument("--deck", default="")
    p.add_argument("--kind", default="")
    p.add_argument("--status", default="")
    p.add_argument("--sort", default="panel", choices=["panel", "bank", "created"])
    p.add_argument("--top", type=int, default=40)
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("rank")
    p.add_argument("--deck", required=True)
    p.add_argument("--metric", default="panel", choices=["panel", "bank"])
    p.add_argument("--top", type=int, default=10)
    p.set_defaults(func=cmd_rank)

    p = sub.add_parser("show")
    p.add_argument("key")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("verify")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("export-strong")
    p.add_argument("--top", type=int, default=4)
    p.add_argument("--metric", default="panel", choices=["panel", "bank"])
    p.add_argument("--out", default="decks/strong_roster.tsv")
    p.set_defaults(func=cmd_export_strong)

    a = ap.parse_args()
    return a.func(a) or 0


if __name__ == "__main__":
    sys.exit(main())
