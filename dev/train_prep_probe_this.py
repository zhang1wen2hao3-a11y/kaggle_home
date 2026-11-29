import json

import numpy as np
import torch
import torch.nn as nn

FEATS = ["turn", "turn_bucket", "top_known", "attack_avail", "prep_avail",
         "prep_taken", "energy", "bench", "hand", "prizes", "active_slowking"]
rows = []
for line in open("data/26c6_prep_labels_human.jsonl", encoding="utf-8"):
    r = json.loads(line)
    rows.append((r["file"], [float(r[k]) for k in FEATS], float(r["attack_this"]), float(r["attack_1"])))
files = sorted({r[0] for r in rows})
rng = np.random.default_rng(0); rng.shuffle(files)
val = set(files[: max(1, len(files) // 5)])
tr = [r for r in rows if r[0] not in val]
va = [r for r in rows if r[0] in val]
Xtr = torch.tensor([r[1] for r in tr]); Ytr = torch.tensor([r[2] for r in tr])
Xva = torch.tensor([r[1] for r in va]); Yva = torch.tensor([r[2] for r in va])
mu, sd = Xtr.mean(0), Xtr.std(0).clamp_min(1e-6)
Xtr = (Xtr - mu) / sd; Xva = (Xva - mu) / sd
print("train", len(tr), "val", len(va), "pos", float(Ytr.mean()), float(Yva.mean()))
net = nn.Sequential(nn.Linear(len(FEATS), 32), nn.ReLU(), nn.Linear(32, 1))
opt = torch.optim.Adam(net.parameters(), lr=1e-3)
pos = float(Ytr.mean()); w = torch.tensor([(1 - pos) / max(pos, 1e-6)])
for ep in range(20):
    perm = torch.randperm(len(Xtr))
    for i in range(0, len(Xtr), 2048):
        idx = perm[i:i + 2048]
        loss = nn.functional.binary_cross_entropy_with_logits(net(Xtr[idx]).squeeze(1), Ytr[idx], pos_weight=w)
        opt.zero_grad(); loss.backward(); opt.step()
with torch.no_grad():
    p = torch.sigmoid(net(Xva).squeeze(1)).numpy()
y = Yva.numpy()

def auc(yy, pp):
    o = np.argsort(pp); yy = yy[o]; r = np.arange(1, len(yy) + 1)
    npos = yy.sum(); nneg = len(yy) - npos
    return float((r[yy == 1].sum() - npos * (npos + 1) / 2) / max(npos * nneg, 1))

print("val_auc_attack_this", f"{auc(y, p):.3f}")
