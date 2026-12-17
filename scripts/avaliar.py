"""Gera relatorios/avaliacao.md com as métricas do modelo de ML."""

import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from triagem.modelo_ml import Triagem, avaliar  # noqa: E402

sinteticos = pd.read_csv(RAIZ / "data" / "chamados.csv")
manual = pd.read_csv(RAIZ / "data" / "teste_manual.csv")

modelo = Triagem().treinar(sinteticos)
prev = pd.DataFrame([modelo.prever(t) for t in manual["texto"]])
acc_cat = accuracy_score(manual["categoria"], prev["categoria"])
acc_pri = accuracy_score(manual["prioridade"], prev["prioridade"])

erros = manual.assign(prev_categoria=prev["categoria"], prev_prioridade=prev["prioridade"])
erros = erros[(erros.categoria != erros.prev_categoria) | (erros.prioridade != erros.prev_prioridade)]

texto = f"""# Avaliação do modelo de ML

## 1. Teste com chamados escritos à mão (o número que importa)

{len(manual)} chamados escritos de forma diferente dos dados de treino, como um cliente real escreveria.

| Tarefa | Acurácia |
| --- | --- |
| Categoria | {acc_cat:.0%} |
| Prioridade | {acc_pri:.0%} |

### Onde o modelo errou

{erros.to_markdown(index=False) if len(erros) else "Nenhum erro."}

## 2. Teste com dados sintéticos (80/20)

Esses números são **otimistas**: os chamados de teste vêm dos mesmos modelos de frase do treino.

{avaliar(sinteticos)}
"""
(RAIZ / "relatorios" / "avaliacao.md").write_text(texto, encoding="utf-8")
print(texto[:1500])
