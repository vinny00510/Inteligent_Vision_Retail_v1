
import shutil
import random
import json
from pathlib import Path

random.seed(42)

PASTA_IMAGENS = Path("fotos_para_marcar")
PASTA_ROTULOS = Path("rotulos_yolo")
EXTS = ["*.jpg", "*.jpeg", "*.png", "*.bmp", "*.webp"]

for p in ["dataset/images/train", "dataset/images/val", "dataset/labels/train", "dataset/labels/val"]:
    Path(p).mkdir(parents=True, exist_ok=True)

imagens = []
for ext in EXTS:
    imagens.extend(sorted(PASTA_IMAGENS.glob(ext)))

pares = []
for img in imagens:
    lbl = PASTA_ROTULOS / f"{img.stem}.txt"
    if lbl.exists() and lbl.read_text(encoding="utf-8").strip():
        pares.append((img, lbl))
    else:
        print(f"Ignorado sem rótulo: {img.name}")

if len(pares) < 2:
    print("Poucas imagens marcadas. Marque pelo menos 2 imagens antes de preparar o dataset.")
    raise SystemExit

random.shuffle(pares)
qtd_val = max(1, int(len(pares) * 0.2))
val = pares[:qtd_val]
train = pares[qtd_val:]

if not train:
    train = val

# Limpa dataset anterior
for pasta in ["dataset/images/train", "dataset/images/val", "dataset/labels/train", "dataset/labels/val"]:
    for f in Path(pasta).glob("*"):
        f.unlink()


def copiar(pares, split):
    for img, lbl in pares:
        shutil.copy2(img, Path(f"dataset/images/{split}") / img.name)
        shutil.copy2(lbl, Path(f"dataset/labels/{split}") / lbl.name)

copiar(train, "train")
copiar(val, "val")

with open("produtos_config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

classes = config["classes"]
yaml_text = "path: dataset\ntrain: images/train\nval: images/val\n\nnames:\n"
for i, nome in enumerate(classes):
    yaml_text += f"  {i}: {nome}\n"

Path("data.yaml").write_text(yaml_text, encoding="utf-8")

print(f"Dataset preparado.")
print(f"Treino: {len(train)} imagens")
print(f"Validação: {len(val)} imagens")
print("Arquivo data.yaml criado.")
