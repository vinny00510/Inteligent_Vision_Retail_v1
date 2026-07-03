
from ultralytics import YOLO
from pathlib import Path

if not Path("data.yaml").exists():
    print("Arquivo data.yaml não encontrado. Rode primeiro: python 03_preparar_dataset.py")
    raise SystemExit

print("Carregando YOLOv8n...")
model = YOLO("yolov8n.pt")

print("Iniciando treinamento...")
print("Para MVP, os parâmetros estão leves. Depois podemos aumentar epochs/imgsz.")

model.train(
    data="data.yaml",
    epochs=50,
    imgsz=640,
    batch=4,
    name="inteligent_vision_retail",
    project="runs/detect",
    exist_ok=True
)

print("\nTreinamento finalizado.")
print("Modelo salvo em: runs/detect/inteligent_vision_retail/weights/best.pt")
