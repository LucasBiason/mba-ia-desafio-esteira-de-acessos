import json
from pathlib import Path

import pytest

from esteira.models.acesso import Acesso
from esteira.policies.acesso import abrangencia, admissao, email_corporativo


@pytest.mark.parametrize(
    ("nome", "email"),
    [
        ("Álvaro de Sá", "alvaro.sa@nimbus.dev"),
        ("  Maria  da  Conceição  ", "maria.conceicao@nimbus.dev"),
        ("João D'Ávila", "joao.davila@nimbus.dev"),
    ],
)
def test_email(nome, email):
    assert email_corporativo(nome) == email


def test_nome_incompleto():
    with pytest.raises(ValueError):
        email_corporativo("Alguém")


def test_lotes_sem_repeticao_e_sensiveis_so_quando_presentes():
    politica = {
        "todos": {"email": True, "canais": ["base", "triagem"]},
        "por_time": {
            "a": {"canais": ["triagem"], "times_github": ["a"]},
            "b": {"canais": ["b"]},
        },
        "por_nivel": {"z": {"canais": ["base"], "papeis_nuvem": ["interno"]}},
        "sensiveis": {"canais": ["triagem"], "times_github": ["infra"]},
    }
    comuns, reservados = admissao(politica, "a", "z")
    assert comuns == [
        Acesso("chat", "base"),
        Acesso("email", "conta"),
        Acesso("github", "a"),
        Acesso("nuvem", "interno"),
    ]
    assert reservados == [Acesso("chat", "triagem")]
    assert Acesso("chat", "b") in abrangencia(politica)
    assert Acesso("github", "infra") in abrangencia(politica)


def test_perfis_do_exercicio():
    politica = json.loads(Path("dados/politica.json").read_text())
    comuns, reservados = admissao(politica, "risco", "pleno")
    assert len(comuns) == 8 and not reservados
    assert admissao(politica, "plataforma", "senior")[1] == [
        Acesso("github", "infraestrutura"),
        Acesso("nuvem", "deploy-producao"),
    ]
