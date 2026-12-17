"""Modelo clássico de Machine Learning: TF-IDF + Regressão Logística.

Rápido, barato e explicável. Serve de base de comparação para o modo com LLM.
"""

from __future__ import annotations

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


def criar_pipeline() -> Pipeline:
    return Pipeline([
        # n-gramas de caracteres aguentam erro de digitação ("impresora")
        ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), strip_accents="unicode", lowercase=True)),
        ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
    ])


class Triagem:
    def __init__(self):
        self.categoria = criar_pipeline()
        self.prioridade = criar_pipeline()

    def treinar(self, df: pd.DataFrame) -> "Triagem":
        self.categoria.fit(df["texto"], df["categoria"])
        self.prioridade.fit(df["texto"], df["prioridade"])
        return self

    def prever(self, texto: str) -> dict:
        resultado = {}
        for campo, modelo in (("categoria", self.categoria), ("prioridade", self.prioridade)):
            probs = modelo.predict_proba([texto])[0]
            classes = modelo.classes_
            melhor = probs.argmax()
            resultado[campo] = classes[melhor]
            resultado[f"confianca_{campo}"] = round(float(probs[melhor]), 3)
        return resultado


def avaliar(df: pd.DataFrame, semente: int = 42) -> str:
    """Treina com 80% e mede no 20% que o modelo nunca viu."""
    treino, teste = train_test_split(df, test_size=0.2, random_state=semente, stratify=df["categoria"])
    modelo = Triagem().treinar(treino)
    partes = []
    for campo, pipe in (("categoria", modelo.categoria), ("prioridade", modelo.prioridade)):
        rel = classification_report(teste[campo], pipe.predict(teste["texto"]), digits=3, zero_division=0)
        partes.append(f"### {campo.capitalize()}\n\n```\n{rel}\n```")
    return "\n\n".join(partes)
