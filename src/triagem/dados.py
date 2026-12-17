"""Gera um conjunto SINTÉTICO de chamados de suporte de um sistema de pedidos para restaurantes.

Os textos são montados a partir de modelos com variações (sinônimos, erros de digitação,
informalidade) para parecer o que chega no WhatsApp. Não são dados reais de clientes.
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

CATEGORIAS = {
    "Impressão": [
        "a impressora {nao} imprime os pedidos", "pedido {nao} sai na impressora da cozinha",
        "impressora termica parou de imprimir", "o cupom sai em branco", "como configuro a impressora nova",
        "trocamos de computador e a impressora sumiu",
    ],
    "Cardápio e cadastro": [
        "como cadastro um produto novo", "mudei o preço e {nao} atualizou no cardápio",
        "quero adicionar foto nos pratos", "como faço adicional de bacon", "preciso pausar um item que acabou",
        "o produto sumiu do cardápio",
    ],
    "Pagamento": [
        "o pix do cliente {nao} caiu", "cliente pagou no cartão e o pedido ficou pendente",
        "quando cai o dinheiro das vendas no cartão", "pagamento online {nao} aparece", "cobrança em dobro do cliente",
    ],
    "Integração": [
        "os pedidos {nao} estão chegando no outro sistema", "a integração com o PDV parou",
        "pedido do ifood {nao} entra no sistema", "o token da integração venceu", "como integro com meu sistema de gestão",
    ],
    "Acesso e conta": [
        "esqueci minha senha", "{nao} consigo entrar no painel", "quero adicionar um funcionário no painel",
        "meu usuário foi bloqueado", "como mudo o email da conta",
    ],
    "Domínio": [
        "meu dominio proprio {nao} abre", "como uso meu domínio no cardápio", "configurei o CNAME e {nao} funcionou",
        "o site aparece como inseguro", "o link do cardápio mudou",
    ],
}

URGENTE = ["urgente", "estamos sem receber pedido", "no meio do almoço", "loja cheia", "perdendo venda", "AGORA"]
CALMO = ["quando puderem", "dúvida rápida", "sem pressa", "pra semana que vem", "só uma dúvida"]
ABERTURAS = ["oi", "bom dia", "boa noite", "olá, tudo bem?", "", "pessoal", "socorro"]
NAO = ["não", "nao", "n", "não tá", "ainda não"]

# Categorias que param a operação viram críticas quando o texto indica urgência
CATEGORIAS_OPERACAO = {"Impressão", "Pagamento", "Integração"}


def prioridade(categoria: str, urgente: bool) -> str:
    if urgente and categoria in CATEGORIAS_OPERACAO:
        return "Crítica"
    if urgente or categoria in CATEGORIAS_OPERACAO:
        return "Alta"
    return "Normal"


def erro_digitacao(texto: str, rng: random.Random) -> str:
    if len(texto) < 6 or rng.random() > 0.25:
        return texto
    i = rng.randrange(1, len(texto) - 1)
    return texto[:i] + texto[i + 1:]  # apaga uma letra


def gerar(n: int = 900, semente: int = 42) -> list[dict]:
    rng = random.Random(semente)
    linhas = []
    for _ in range(n):
        categoria = rng.choice(list(CATEGORIAS))
        modelo = rng.choice(CATEGORIAS[categoria]).format(nao=rng.choice(NAO))
        urgente = rng.random() < 0.35
        extra = rng.choice(URGENTE if urgente else CALMO + [""])
        corpo = [modelo, extra]
        if rng.random() < 0.3:
            corpo.reverse()  # às vezes a urgência vem antes do problema
        partes = [rng.choice(ABERTURAS), *corpo]
        texto = erro_digitacao(" ".join(p for p in partes if p).strip(), rng)
        linhas.append({"texto": texto, "categoria": categoria, "prioridade": prioridade(categoria, urgente)})
    return linhas


def salvar(caminho: Path, linhas: list[dict]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["texto", "categoria", "prioridade"])
        w.writeheader()
        w.writerows(linhas)


if __name__ == "__main__":
    destino = Path(__file__).resolve().parents[2] / "data" / "chamados.csv"
    salvar(destino, gerar())
    print(f"Gerado: {destino}")
