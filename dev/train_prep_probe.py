import json

import numpy as np
import torch
import torch.nn as nn

FEATS = ["turn", "turn_bucket", "top_known", "attack_avail", "prep_avail",
         "prep_taken", "energy", "bench", "hand", "prizes", "active_slowking"]
rows = []
for line in open("data/26c6_prep_labels_human.jsonl", encoding="utf-8"):
    r = json.loads(line)
    rows.append((r["file"], [float(r[k]) for k in FEATS], float(r["attack_2"]), float(r["attack_3"])))
files = sorted({r[0] for r in rows})
rng = np.random.default_rng(0)
rng.shuffle(files)
val_files = set(files[: max(1, len(files) // 5)])
tr = [r for r in rows if r[0] not in val_files]
va = [r for r in rows if r[0] in val_files]


def data(xs):
    x = np.asarray([r[1] for r in xs], np.float32)
    y = np.asarray([r[2] for r in xs], np.float32)
    return torch.from_numpy(x), torch.from_numpy(y)


Xtr, Ytr = data(tr)
Xva, Yva = data(va)
mu, sd = Xtr.mean(0), Xtr.std(0).clamp_min(1e-6)
Xtr = (Xtr - mu) / sd
Xva = (Xva - mu) / sd
print("train", len(tr), "val", len(va), "pos", float(Ytr.mean()), float(Yva.mean()))
net = nn.Sequential(nn.Linear(len(FEATS), 32), nn.ReLU(), nn.Linear(32, 1))
opt = torch.optim.Adam(net.parameters(), lr=1e-3)
pos = float(Ytr.mean())
w = torch.tensor([(1 - pos) / max(pos, 1e-6)])
for ep in range(30):
    perm = torch.randperm(len(Xtr))
    for i in range(0, len(Xtr), 2048):
        idx = perm[i:i + 2048]
        loss = nn.functional.binary_cross_entropy_with_logits(net(Xtr[idx]).squeeze(1), Ytr[idx], pos_weight=w)
        opt.zero_grad(); loss.backward(); opt.step()


def auc(y, p):
    order = np.argsort(p)
    y = y[order]
    ranks = np.arange(1, len(y) + 1)
    npos = y.sum(); nneg = len(y) - npos
    if not npos or not nneg:
        return 0.5
    return float((ranks[y == 1].sum() - npos * (npos + 1) / 2) / (npos * nneg))


with torch.no_grad():
    p = torch.sigmoid(net(Xva).squeeze(1)).numpy()
print("val_auc_attack2", f"{auc(Yva.numpy(), p):.3f}")
for th in (0.3, 0.5, 0.7):
    pred = p >= th
    tp = int((pred & (Yva.numpy() == 1)).sum()); fp = int((pred & (Yva.numpy() == 0)).sum())
    fn = int((~pred & (Yva.numpy() == 1)).sum())
    print("th", th, "precision", tp / max(tp + fp, 1), "recall", tp / max(tp + fn, 1))
