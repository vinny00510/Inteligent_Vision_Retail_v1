
# Inteligent Vision Retail v1

Este MVP foi feito para você começar o projeto de visão computacional para mercados, distribuidoras, hortifrutis e prateleiras.

Ele permite:

1. Separar fotos de produtos/prateleiras.
2. Marcar os produtos manualmente com retângulos.
3. Treinar um modelo YOLO personalizado.
4. Detectar e contar produtos em novas fotos.
5. Comparar com estoque mínimo e ideal.
6. Gerar alertas de ruptura e pedido sugerido.
7. Exportar resultado em CSV e imagem.
8. Abrir um dashboard simples em Streamlit.

---

## 1. Estrutura de pastas

Depois de extrair o ZIP, rode:

```cmd
python 00_criar_pastas.py
```

Ele criará:

```text
Inteligent_Vision_Retail_v1
│
├── fotos_para_marcar
├── rotulos_yolo
├── dataset
│   ├── images
│   │   ├── train
│   │   └── val
│   └── labels
│       ├── train
│       └── val
├── fotos_teste
├── resultados
└── runs
```

---

## 2. Onde colocar as fotos

### Fotos para treino

Coloque as fotos que você vai usar para ensinar a IA em:

```text
fotos_para_marcar
```

Exemplos:

```text
fotos_para_marcar\prateleira_001.jpg
fotos_para_marcar\prateleira_002.jpg
fotos_para_marcar\prateleira_003.jpg
```

### Fotos para teste

Depois que treinar, coloque fotos novas em:

```text
fotos_teste
```

Exemplo:

```text
fotos_teste\teste_001.jpg
```

---

## 3. Quais produtos o MVP reconhece inicialmente

O arquivo `produtos_config.json` vem com:

```json
"classes": [
    "coca_cola",
    "pepsi",
    "fanta",
    "agua"
]
```

Você pode alterar depois, mas no começo recomendo manter poucos produtos.

Muito importante: para o modelo aprender Coca-Cola, Pepsi, Fanta e Água, você precisa marcar exemplos desses produtos nas fotos.

---

## 4. Como instalar

### 4.1 Instale o Python

Baixe pelo site oficial:

https://www.python.org/downloads/

Durante a instalação, marque:

```text
Add Python to PATH
```

Teste:

```cmd
python --version
```

---

### 4.2 Instale dependências

Clique duas vezes em:

```text
01_instalar_dependencias.bat
```

Ou manualmente:

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Na primeira vez, o YOLO pode baixar `yolov8n.pt`. Deixe a internet ligada na primeira execução.

---

## 5. Como marcar os produtos nas fotos

Depois de colocar fotos em `fotos_para_marcar`, rode:

```cmd
python 02_marcar_produtos.py
```

Ou clique:

```text
02_marcar_produtos.bat
```

### Como funciona a marcação

A tela abrirá uma foto por vez.

Você deve:

1. escolher a classe/produto;
2. clicar e arrastar um retângulo em volta do produto;
3. repetir para todos os produtos visíveis;
4. salvar e avançar para a próxima foto.

### Teclas importantes

- `1`, `2`, `3`, `4` selecionam o produto.
- `u` desfaz a última marcação da imagem atual.
- `s` salva as marcações da imagem atual.
- `n` salva e vai para a próxima imagem.
- `p` volta para a imagem anterior.
- `q` sai.

### Produtos padrão

```text
1 = coca_cola
2 = pepsi
3 = fanta
4 = agua
```

O programa salva os rótulos em:

```text
rotulos_yolo
```

---

## 6. Preparar dataset

Depois de marcar as fotos, rode:

```cmd
python 03_preparar_dataset.py
```

Ou clique:

```text
03_preparar_dataset.bat
```

Isso divide automaticamente as imagens em treino e validação:

```text
80% treino
20% validação
```

---

## 7. Treinar o modelo

Rode:

```cmd
python 04_treinar_modelo.py
```

Ou clique:

```text
04_treinar_modelo.bat
```

O modelo treinado ficará em:

```text
runs\detect\inteligent_vision_retail\weights\best.pt
```

Esse arquivo `best.pt` é o cérebro treinado do seu Inteligent Vision Retail.

---

## 8. Detectar e contar produtos em uma foto

Coloque uma foto em:

```text
fotos_teste
```

Depois rode:

```cmd
python 05_detectar_prateleira.py --imagem fotos_teste\teste_001.jpg
```

Ou clique:

```text
05_detectar_prateleira.bat
```

O resultado será salvo em:

```text
resultados\resultado_teste_001.jpg
resultados\resultado_teste_001.csv
```

A imagem mostra as caixas de detecção e o CSV mostra:

```text
produto;quantidade;minimo;ideal;pedido_sugerido;status
```

---

## 9. Abrir dashboard

Depois de gerar resultados, rode:

```cmd
streamlit run 06_dashboard_streamlit.py
```

Ou clique:

```text
06_dashboard_streamlit.bat
```

O navegador abrirá com um painel simples do Inteligent Vision Retail.

---

## 10. Como alterar produtos, mínimos e ideais

Abra:

```text
produtos_config.json
```

Exemplo:

```json
"estoque_minimo": {
    "coca_cola": 5,
    "pepsi": 5,
    "fanta": 3,
    "agua": 3
}
```

Se quiser que Coca-Cola gere alerta quando tiver menos de 10 unidades:

```json
"coca_cola": 10
```

Para pedido sugerido, o sistema usa:

```text
pedido_sugerido = estoque_ideal - quantidade_detectada
```

Exemplo:

```text
Coca-Cola detectada: 3
Ideal: 20
Pedido sugerido: 17
```

---

## 11. Quantas fotos preciso?

Para teste inicial:

```text
20 a 50 fotos
```

Para um MVP mais apresentável:

```text
100 a 300 fotos
```

Para algo comercial mais confiável:

```text
500+ fotos, com iluminação, ângulos e prateleiras diferentes
```

Recomendação: comece com poucos produtos de uma categoria, por exemplo bebidas.

---

## 12. Observação importante

Este MVP não reconhece Coca-Cola magicamente. Ele precisa ser treinado com fotos marcadas.

O fluxo correto é:

```text
Fotos reais
↓
Marcação manual dos produtos
↓
Treinamento YOLO
↓
Detecção/contagem em novas fotos
↓
Alertas e pedidos sugeridos
```
