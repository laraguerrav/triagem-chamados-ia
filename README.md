# 🎫 Triagem de chamados de suporte com IA

Classifica automaticamente cada mensagem de suporte por **categoria** (Impressão, Pagamento, Integração...) e **prioridade** (Crítica, Alta, Normal), para o time de Helpdesk atender primeiro quem está perdendo venda.

O projeto compara duas abordagens:

| | Machine Learning clássico | LLM (Claude) |
| --- | --- | --- |
| Como funciona | TF-IDF + Regressão Logística, treinado com exemplos | Prompt com as regras + saída em JSON |
| Custo | Quase zero, roda local | Paga por chamada |
| Velocidade | Milissegundos | Alguns segundos |
| Entende contexto | Pouco (palavras e pedaços de palavras) | Sim ("o motoboy tá esperando" = urgente) |
| Extra | Mostra a confiança da previsão | Escreve um resumo e sugere a primeira resposta ao cliente |

## Resultados do modelo de ML

Testado em **18 chamados escritos à mão**, com frases diferentes das usadas no treino:

| Tarefa | Acurácia |
| --- | --- |
| Categoria | 89% |
| Prioridade | 67% |

A categoria funciona bem. A prioridade é mais difícil, porque depende de contexto ("só quando der" ou "o motoboy tá esperando"), e é aí que o LLM ajuda. O relatório completo, com os erros comentados, está em [`relatorios/avaliacao.md`](relatorios/avaliacao.md).

> **Sobre os dados:** os chamados de treino são **sintéticos**, gerados por `src/triagem/dados.py` a partir de modelos de frases com variações (sinônimos, informalidade e erros de digitação). Por isso o teste 80/20 nos dados sintéticos dá números otimistas, e o teste manual é o que vale.

## Como funciona

```mermaid
flowchart LR
    M[Mensagem do cliente] --> ML[Modelo de ML]
    M --> LLM[Claude]
    ML --> C[Categoria + prioridade + confiança]
    LLM --> V{Validação}
    V -->|valores válidos| J[Categoria, prioridade, resumo e resposta sugerida]
    V -->|valor inventado| E[Erro tratado]
```

- **N-gramas de caracteres:** o modelo de ML olha pedaços de 2 a 5 letras, então "impresora" (com erro) ainda parece "impressora".
- **Saída do LLM validada:** o código só aceita categorias e prioridades conhecidas. Se o modelo inventar uma categoria, a resposta é rejeitada.

## Como rodar

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sua_chave"   # só para o modo com Claude

PYTHONPATH=src python -m triagem.dados   # gera data/chamados.csv
python scripts/avaliar.py                 # gera relatorios/avaliacao.md
streamlit run app.py
pytest
```

## Estrutura

```
├── app.py                     # interface web (Streamlit)
├── data/
│   ├── chamados.csv           # dados sintéticos de treino
│   └── teste_manual.csv       # chamados escritos à mão para o teste
├── relatorios/avaliacao.md
├── scripts/avaliar.py
├── src/triagem/
│   ├── dados.py               # gerador de dados sintéticos
│   ├── modelo_ml.py           # TF-IDF + Regressão Logística
│   └── llm.py                 # classificação com Claude + validação
└── tests/
```

## Próximos passos

- Treinar com chamados reais (anonimizados)
- Medir a acurácia do modo LLM no mesmo teste manual
- Encaminhar o ticket automaticamente para a fila certa (Zendesk, Movidesk)

---
Feito por **Lara Guerra** · [Portfólio](https://laraguerrav.github.io) · [LinkedIn](https://linkedin.com/in/laraguerra)
