
import argparse
import json
from pathlib import Path
import cv2
import pandas as pd
from ultralytics import YOLO


def carregar_config():
    with open("produtos_config.json", "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Detecta e conta produtos na prateleira")
    parser.add_argument("--imagem", required=True, help="Caminho da imagem de teste")
    parser.add_argument("--modelo", default=None, help="Caminho do modelo best.pt")
    args = parser.parse_args()

    config = carregar_config()
    classes = config["classes"]
    nomes_exibicao = config.get("nomes_exibicao", {})
    minimo = config.get("estoque_minimo", {})
    ideal = config.get("estoque_ideal", {})
    conf_min = float(config.get("confianca_minima", 0.35))

    modelo_path = args.modelo or config.get("modelo_padrao")
    if not modelo_path or not Path(modelo_path).exists():
        print("Modelo treinado não encontrado.")
        print("Esperado em: runs/detect/inteligent_vision_retail/weights/best.pt")
        print("Rode primeiro o treinamento: python 04_treinar_modelo.py")
        raise SystemExit

    img_path = Path(args.imagem)
    if not img_path.exists():
        print(f"Imagem não encontrada: {img_path}")
        raise SystemExit

    img = cv2.imread(str(img_path))
    if img is None:
        print(f"Erro ao abrir imagem: {img_path}")
        raise SystemExit

    model = YOLO(modelo_path)
    result = model(img, conf=conf_min, verbose=False)[0]

    contagem = {c: 0 for c in classes}
    saida_img = img.copy()

    for box in result.boxes:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        if cls_id < 0 or cls_id >= len(classes):
            continue
        classe = classes[cls_id]
        contagem[classe] += 1
        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        nome = nomes_exibicao.get(classe, classe)
        cv2.rectangle(saida_img, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(saida_img, f"{nome} {conf:.2f}", (x1, max(20, y1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    linhas = []
    for classe in classes:
        qtd = contagem[classe]
        min_qtd = int(minimo.get(classe, 0))
        ideal_qtd = int(ideal.get(classe, min_qtd))
        pedido = max(0, ideal_qtd - qtd) if qtd < min_qtd else 0
        status = "RUPTURA" if qtd == 0 else ("ABAIXO_MINIMO" if qtd < min_qtd else "OK")
        linhas.append({
            "produto": nomes_exibicao.get(classe, classe),
            "classe": classe,
            "quantidade": qtd,
            "minimo": min_qtd,
            "ideal": ideal_qtd,
            "pedido_sugerido": pedido,
            "status": status
        })

    Path("resultados").mkdir(exist_ok=True)
    base = img_path.stem
    out_img = Path("resultados") / f"resultado_{base}.jpg"
    out_csv = Path("resultados") / f"resultado_{base}.csv"

    df = pd.DataFrame(linhas)
    df.to_csv(out_csv, sep=";", index=False, encoding="utf-8-sig")

    y = 30
    cv2.rectangle(saida_img, (10, 10), (460, 40 + len(linhas) * 28), (0, 0, 0), -1)
    cv2.putText(saida_img, "Inteligent Vision - Contagem", (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    y += 30
    for row in linhas:
        cor = (0, 255, 0) if row["status"] == "OK" else (0, 165, 255) if row["status"] == "ABAIXO_MINIMO" else (0, 0, 255)
        texto = f"{row['produto']}: {row['quantidade']} un. | {row['status']}"
        cv2.putText(saida_img, texto, (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.58, cor, 2)
        y += 28

    cv2.imwrite(str(out_img), saida_img)

    print("\nResultado da contagem:")
    print(df.to_string(index=False))
    print(f"\nImagem salva em: {out_img}")
    print(f"CSV salvo em: {out_csv}")

    cv2.namedWindow("Inteligent Vision - Resultado", cv2.WINDOW_NORMAL)
    cv2.imshow("Inteligent Vision - Resultado", saida_img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
