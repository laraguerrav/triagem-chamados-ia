"""Modo com LLM: o Claude classifica, resume e sugere uma primeira resposta ao cliente."""

from __future__ import annotations

import json
import os
import re

from .dados import CATEGORIAS

MODELO = os.getenv("MODELO", "claude-sonnet-5-5")
PRIORIDADES = ["Crítica", "Alta", "Normal"]

PROMPT = """Você faz a triagem de chamados de suporte de um sistema de pedidos para restaurantes.
Categorias possíveis: {categorias}.
Prioridade: "Crítica" se o restaurante está sem conseguir vender ou receber pedidos agora; "Alta" se afeta pedidos ou pagamentos; "Normal" para dúvidas e configurações.

Responda SOMENTE com um JSON neste formato:
{{"categoria": "...", "prioridade": "...", "resumo": "uma frase", "resposta_sugerida": "primeira resposta curta e educada ao cliente, em português"}}

Chamado: \"\"\"{texto}\"\"\""""


def extrair_json(texto: str) -> dict:
    achado = re.search(r"\{.*\}", texto, re.S)
    if not achado:
        raise ValueError("O modelo não devolveu JSON.")
    return json.loads(achado.group())


def validar(dados: dict) -> dict:
    """Nunca confiar cegamente na saída do modelo: só aceita valores conhecidos."""
    if dados.get("categoria") not in CATEGORIAS:
        raise ValueError(f"Categoria inválida: {dados.get('categoria')}")
    if dados.get("prioridade") not in PRIORIDADES:
        raise ValueError(f"Prioridade inválida: {dados.get('prioridade')}")
    return dados


def classificar(texto: str, cliente=None) -> dict:
    if cliente is None:
        import anthropic

        cliente = anthropic.Anthropic()
    msg = cliente.messages.create(
        model=MODELO,
        max_tokens=400,
        messages=[{"role": "user", "content": PROMPT.format(categorias=", ".join(CATEGORIAS), texto=texto)}],
    )
    saida = "".join(b.text for b in msg.content if b.type == "text")
    return validar(extrair_json(saida))
