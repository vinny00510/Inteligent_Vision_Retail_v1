
from pathlib import Path

pastas = [
    "fotos_para_marcar",
    "rotulos_yolo",
    "dataset/images/train",
    "dataset/images/val",
    "dataset/labels/train",
    "dataset/labels/val",
    "fotos_teste",
    "resultados",
    "runs"
]

for pasta in pastas:
    Path(pasta).mkdir(parents=True, exist_ok=True)
    print(f"OK: {pasta}")

print("\nEstrutura criada com sucesso.")
print("Coloque as fotos de treino em: fotos_para_marcar")
print("Coloque as fotos de teste em: fotos_teste")
