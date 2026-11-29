import json

import numpy as np
import torch
import torch.nn as nn

z = np.load("data/bc_26c6_top.npz")
X = np.memmap("data/bc_26c6_top.f32", dtype=np.float32, mode="r", shape=(len(z["y"]), 10944))
lab = {}
for line in open("data/26c6_prep_labels_human.jsonl", encoding="utf-8"):
    r = json.loads(line)
    lab[(r["file"], int(r["step"]), int(r["seat"]))] = float(r["attack_2"])
keys = list(zip(z["src_file"], z["step"].astype(int), z["seat"].astype(int)))
y_all = np.array([lab.get(k, -1) for k in keys], np.float32)
idx = np.where(y_all >= 0)[0]
y = y_all[idx]
files = np.array([k[0] for k in keys])[idx]
uf = sorted(set(files.tolist()))
rng = np.random.default_rng(0); rng.shuffle(uf)
val_files = set(uf[: max(1, len(uf) // 5)])
tr_pos = np.where([f not in val_files for f in files])[0]
va_pos = np.where([f in val_files for f in files])[0]
Xtr_idx, Xva_idx = idx[tr_pos], idx[va_pos]
ytr, yva = y[tr_pos], y[va_pos]
print("frames", len(idx), "train", len(ytr), "val", len(yva), "pos", float(y.mean()))
net = nn.Sequential(nn.Linear(10944, 64), nn.ReLU(), nn.Linear(64, 1))
opt = torch.optim.Adam(net.parameters(), lr=1e-4)
pos = float(ytr.mean()); w = torch.tensor([(1 - pos) / max(pos, 1e-6)])
for ep in range(8):
    perm = np.random.permutation(len(ytr))
    for i in range(0, len(perm), 1024):
        pp = perm[i:i + 1024]
        oi = np.sort(Xtr_idx[pp])
        # y must be reordered to the same sorted order
        order = np.argsort(Xtr_idx[pp])
        xb = torch.from_numpy(np.asarray(X[oi]))
        yb = torch.from_numpy(ytr[pp[order]])
        loss = nn.functional.binary_cross_entropy_with_logits(net(xb).squeeze(1), yb, pos_weight=w)
        opt.zero_grad(); loss.backward(); opt.step()
    print("epoch", ep + 1, flush=True)


def auc(yy, p):
    o = np.argsort(p); yy = yy[o]; r = np.arange(1, len(yy) + 1)
    npos = yy.sum(); nneg = len(yy) - npos
    return float((r[yy == 1].sum() - npos * (npos + 1) / 2) / max(npos * nneg, 1))


out = []
with torch.no_grad():
    for i in range(0, len(Xva_idx), 2048):
        oi = np.sort(Xva_idx[i:i + 2048])
        out.append(torch.sigmoid(net(torch.from_numpy(np.asarray(X[oi]))).squeeze(1)).numpy())
p = np.concatenate(out)
# align predictions to yva order (original Xva_idx); batches sorted, so reorder
pred = np.zeros(len(yva), np.float32)
for i in range(0, len(Xva_idx), 2048):
    seg = Xva_idx[i:i + 2048]
    order = np.argsort(seg)
    pred[i + order] = out[i // 2048]
print("val_auc", f"{auc(yva, pred):.3f}")
