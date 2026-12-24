"""Entrena una red que estima el precio (libras) a partir de una foto frontal.

ViT-S/32 preentrenado en ImageNet-21k. La salida principal es log(precio); dos salidas
auxiliares (modelo y año) obligan a la red a aprender las dos cosas que más pesan.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import timm
import torch
import torch.nn as nn
import torch.nn.functional as F


class RedPrecio(nn.Module):
    def __init__(self, n_modelos, n_anios=19, preentrenado=True):
        super().__init__()
        self.base = timm.create_model("vit_small_patch32_224.augreg_in21k", pretrained=preentrenado,
                                      num_classes=0, drop_path_rate=0.1)
        self.precio = nn.Linear(384, 1)
        self.modelo = nn.Linear(384, n_modelos)
        self.anio = nn.Linear(384, n_anios)
        nn.init.zeros_(self.precio.weight)
        nn.init.zeros_(self.precio.bias)

    def forward(self, x):
        f = self.base(x)
        return self.precio(f)[:, 0], self.modelo(f), self.anio(f)


def metricas(real, log_pred):
    pred, log_real = np.exp(log_pred), np.log(real)
    rel = np.abs(real - pred) / real
    return {"MAE": float(np.abs(real - pred).mean()), "MdAPE": float(np.median(rel) * 100),
            "MAPE": float(rel.mean() * 100),
            "R2_log": float(1 - ((log_real - log_pred) ** 2).mean() / log_real.var())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", default="data/processed/dvm")
    ap.add_argument("--nombre", default="completo")
    ap.add_argument("--fotos", type=int, default=0, help="0 usa todas las de entrenamiento")
    ap.add_argument("--epocas", type=float, default=4)
    ap.add_argument("--sin-auxiliares", action="store_true")
    a = ap.parse_args()
    datos = Path(a.datos)
    disp = "cuda" if torch.cuda.is_available() else "cpu"
    amp = torch.autocast(disp, dtype=torch.bfloat16)
    torch.manual_seed(42)
    rng = np.random.default_rng(42)

    df = pd.read_parquet(datos / "d.parquet")
    X = np.load(datos / "X.npy", mmap_mode="r")
    y = np.log(df["price"].to_numpy()).astype(np.float32)
    train = np.where(df["split"] == "train")[0]
    mu, sd = float(y[train].mean()), float(y[train].std())
    if a.fotos:
        train = np.sort(rng.permutation(train)[:a.fotos])
    modelo = pd.factorize(df["Genmodel_ID"])[0]
    anio = (df["year"].to_numpy() - 2000).clip(0, 18)

    red = RedPrecio(modelo.max() + 1).to(disp)
    cabezas = [p for n, p in red.named_parameters() if not n.startswith("base.")]
    lote = 64
    pasos = max(1, int(len(train) * a.epocas / lote))
    opt = torch.optim.AdamW([{"params": red.base.parameters(), "lr": 1e-4},
                             {"params": cabezas, "lr": 1e-3}], weight_decay=0.05)
    plan = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda i: min(1, (i + 1) / (0.05 * pasos + 1)) * (0.5 + 0.5 * math.cos(math.pi * i / pasos)))

    def tensor(arr):
        return torch.from_numpy(arr).to(disp).permute(0, 3, 1, 2).float() / 127.5 - 1

    def lote_train(ix):
        arr = np.empty((len(ix), 224, 224, 3), np.uint8)
        for k, i in enumerate(ix):
            r, c = rng.integers(0, 33, 2)
            z = X[i, r:r + 224, c:c + 224]
            arr[k] = z[:, ::-1] if rng.random() < 0.5 else z
        x = tensor(arr)
        contraste = 1 + 0.3 * (torch.rand(len(ix), 1, 1, 1, device=disp) - 0.5)
        brillo = 0.2 * (torch.rand(len(ix), 1, 1, 1, device=disp) - 0.5)
        return (x * contraste + brillo).clamp(-1, 1)

    @torch.inference_mode()
    def predecir(split):
        red.eval()
        ix, out = np.where(df["split"] == split)[0], []
        for i in range(0, len(ix), 128):
            x = tensor(X[ix[i:i + 128], 16:240, 16:240])
            with amp:
                p = (red(x)[0].float() + red(x.flip(3))[0].float()) / 2
            out.append(p.cpu().numpy())
        return ix, np.concatenate(out) * sd + mu

    orden = np.concatenate([rng.permutation(train) for _ in range(math.ceil(a.epocas) + 1)])
    red.train()
    for i in range(pasos):
        ix = orden[i * lote:(i + 1) * lote]
        x = lote_train(ix)
        objetivo = torch.from_numpy((y[ix] - mu) / sd).float().to(disp)
        with amp:
            p, g, h = red(x)
        perdida = F.smooth_l1_loss(p.float(), objetivo, beta=0.3)
        if not a.sin_auxiliares:
            perdida = perdida + 0.1 * F.cross_entropy(g.float(), torch.from_numpy(modelo[ix]).to(disp))
            perdida = perdida + 0.1 * F.cross_entropy(h.float(), torch.from_numpy(anio[ix]).to(disp))
        opt.zero_grad()
        perdida.backward()
        nn.utils.clip_grad_norm_(red.parameters(), 1.0)
        opt.step()
        plan.step()
        if i % 100 == 0:
            print(f"paso {i}/{pasos}  perdida {perdida.item():.3f}", flush=True)

    torch.save({"pesos": red.state_dict(), "mu": mu, "sd": sd}, datos / f"{a.nombre}.pt")
    for split in ["val", "test"]:
        ix, p = predecir(split)
        np.save(datos / f"pred_{a.nombre}_{split}.npy", p)
        print(split, json.dumps(metricas(df["price"].to_numpy()[ix], p)))


if __name__ == "__main__":
    main()
