
import cv2
import json
from pathlib import Path
import numpy as np

CONFIG = "produtos_config.json"
PASTA_IMAGENS = Path("fotos_para_marcar")
PASTA_ROTULOS = Path("rotulos_yolo")
EXTS = ["*.jpg", "*.jpeg", "*.png", "*.bmp", "*.webp"]

with open(CONFIG, "r", encoding="utf-8") as f:
    config = json.load(f)

CLASSES = config["classes"]
PASTA_ROTULOS.mkdir(exist_ok=True)

imagens = []
for ext in EXTS:
    imagens.extend(sorted(PASTA_IMAGENS.glob(ext)))

if not imagens:
    print("Nenhuma imagem encontrada em fotos_para_marcar")
    raise SystemExit

idx_img = 0
classe_atual = 0
boxes = []
desenhando = False
inicio = None
mouse_pos = None
imagem_original = None
imagem_tela = None


def yolo_para_pixels(linha, w, h):
    partes = linha.strip().split()
    if len(partes) != 5:
        return None
    cls, xc, yc, bw, bh = partes
    cls = int(cls)
    xc, yc, bw, bh = map(float, [xc, yc, bw, bh])
    x1 = int((xc - bw / 2) * w)
    y1 = int((yc - bh / 2) * h)
    x2 = int((xc + bw / 2) * w)
    y2 = int((yc + bh / 2) * h)
    return {"cls": cls, "x1": x1, "y1": y1, "x2": x2, "y2": y2}


def carregar_rotulos(caminho_img, w, h):
    global boxes
    boxes = []
    txt = PASTA_ROTULOS / f"{caminho_img.stem}.txt"
    if txt.exists():
        for linha in txt.read_text(encoding="utf-8").splitlines():
            box = yolo_para_pixels(linha, w, h)
            if box:
                boxes.append(box)


def salvar_rotulos(caminho_img, w, h):
    txt = PASTA_ROTULOS / f"{caminho_img.stem}.txt"
    linhas = []
    for b in boxes:
        x1, y1 = max(0, b["x1"]), max(0, b["y1"])
        x2, y2 = min(w - 1, b["x2"]), min(h - 1, b["y2"])
        if x2 <= x1 or y2 <= y1:
            continue
        xc = ((x1 + x2) / 2) / w
        yc = ((y1 + y2) / 2) / h
        bw = (x2 - x1) / w
        bh = (y2 - y1) / h
        linhas.append(f"{b['cls']} {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}")
    txt.write_text("\n".join(linhas), encoding="utf-8")
    print(f"Salvo: {txt} ({len(linhas)} marcações)")


def desenhar():
    global imagem_tela
    imagem_tela = imagem_original.copy()
    h, w = imagem_tela.shape[:2]

    for b in boxes:
        cor = (0, 255, 0)
        cv2.rectangle(imagem_tela, (b["x1"], b["y1"]), (b["x2"], b["y2"]), cor, 2)
        nome = CLASSES[b["cls"]]
        cv2.putText(imagem_tela, nome, (b["x1"], max(20, b["y1"] - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, cor, 2)

    if desenhando and inicio and mouse_pos:
        cv2.rectangle(imagem_tela, inicio, mouse_pos, (0, 0, 255), 2)

    overlay = imagem_tela.copy()
    cv2.rectangle(overlay, (0, 0), (w, 105), (0, 0, 0), -1)
    imagem_tela = cv2.addWeighted(overlay, 0.55, imagem_tela, 0.45, 0)

    texto1 = f"Imagem {idx_img + 1}/{len(imagens)}: {imagens[idx_img].name}"
    texto2 = f"Classe atual [{classe_atual + 1}]: {CLASSES[classe_atual]}"
    texto3 = "Teclas: 1-9 classe | arraste mouse para marcar | u desfaz | s salva | n proxima | p anterior | q sair"
    cv2.putText(imagem_tela, texto1, (15, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
    cv2.putText(imagem_tela, texto2, (15, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2)
    cv2.putText(imagem_tela, texto3, (15, 88), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)


def mouse_callback(event, x, y, flags, param):
    global desenhando, inicio, mouse_pos, boxes
    if event == cv2.EVENT_LBUTTONDOWN:
        desenhando = True
        inicio = (x, y)
        mouse_pos = (x, y)
    elif event == cv2.EVENT_MOUSEMOVE and desenhando:
        mouse_pos = (x, y)
    elif event == cv2.EVENT_LBUTTONUP and desenhando:
        desenhando = False
        x1, y1 = inicio
        x2, y2 = x, y
        x1, x2 = sorted([x1, x2])
        y1, y2 = sorted([y1, y2])
        if abs(x2 - x1) > 5 and abs(y2 - y1) > 5:
            boxes.append({"cls": classe_atual, "x1": x1, "y1": y1, "x2": x2, "y2": y2})
        inicio = None
        mouse_pos = None
    desenhar()


def carregar_imagem():
    global imagem_original
    img_path = imagens[idx_img]
    imagem_original = cv2.imread(str(img_path))
    if imagem_original is None:
        print(f"Erro ao abrir: {img_path}")
        return False
    h, w = imagem_original.shape[:2]
    carregar_rotulos(img_path, w, h)
    desenhar()
    return True

janela = "Inteligent Vision - Marcador de Produtos"
cv2.namedWindow(janela, cv2.WINDOW_NORMAL)
cv2.setMouseCallback(janela, mouse_callback)
carregar_imagem()

while True:
    cv2.imshow(janela, imagem_tela)
    tecla = cv2.waitKey(20) & 0xFF

    if tecla == ord('q'):
        break
    elif tecla == ord('u'):
        if boxes:
            boxes.pop()
            desenhar()
    elif tecla == ord('s'):
        h, w = imagem_original.shape[:2]
        salvar_rotulos(imagens[idx_img], w, h)
    elif tecla == ord('n'):
        h, w = imagem_original.shape[:2]
        salvar_rotulos(imagens[idx_img], w, h)
        idx_img = min(len(imagens) - 1, idx_img + 1)
        carregar_imagem()
    elif tecla == ord('p'):
        h, w = imagem_original.shape[:2]
        salvar_rotulos(imagens[idx_img], w, h)
        idx_img = max(0, idx_img - 1)
        carregar_imagem()
    elif ord('1') <= tecla <= ord('9'):
        nova = tecla - ord('1')
        if nova < len(CLASSES):
            classe_atual = nova
            desenhar()

cv2.destroyAllWindows()
