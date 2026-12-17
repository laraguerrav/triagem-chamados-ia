import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from triagem.dados import gerar, prioridade  # noqa: E402
from triagem.llm import classificar, extrair_json, validar  # noqa: E402
from triagem.modelo_ml import Triagem  # noqa: E402


def test_dados_sao_reproduziveis():
    assert gerar(20, semente=1) == gerar(20, semente=1)


def test_regra_de_prioridade():
    assert prioridade("Impressão", urgente=True) == "Crítica"
    assert prioridade("Domínio", urgente=True) == "Alta"
    assert prioridade("Acesso e conta", urgente=False) == "Normal"


@pytest.fixture(scope="module")
def modelo():
    return Triagem().treinar(pd.DataFrame(gerar(600)))


def test_modelo_acerta_casos_obvios(modelo):
    assert modelo.prever("a impressora não imprime nada")["categoria"] == "Impressão"
    assert modelo.prever("esqueci a senha do painel")["categoria"] == "Acesso e conta"


def test_extrai_json_mesmo_com_texto_em_volta():
    assert extrair_json('Claro! {"a": 1} Espero ter ajudado')["a"] == 1


def test_rejeita_categoria_inventada_pelo_modelo():
    with pytest.raises(ValueError):
        validar({"categoria": "Financeiro", "prioridade": "Alta"})


def test_classificar_com_modelo_falso():
    saida = '{"categoria": "Pagamento", "prioridade": "Crítica", "resumo": "Pix não confirmado", "resposta_sugerida": "Vou verificar agora."}'
    falso = NS(messages=NS(create=lambda **_: NS(content=[NS(type="text", text=saida)])))
    assert classificar("pix não caiu, motoboy esperando", cliente=falso)["prioridade"] == "Crítica"
