import pytest
from fastapi.testclient import TestClient


from src.main import app

client = TestClient(app)


cidades = [
    "Fortaleza",
    "São Paulo",
    "Rio de Janeiro",
    "Brasília",
    "Salvador",
    "Belo Horizonte",
    "Curitiba",
    "Manaus",
]


UFs = [
    "CE",
    "SP",
    "RJ",
    "DF",
    "BA",
    "MG",
    "PR",
    "AM",
]


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.parametrize("cidade", cidades[:1])
def test_clima(cidade: str):
    response = client.get(f"/api/v1/clima/{cidade}")
    assert response.status_code == 200

    data = response.json()
    assert "cidade" in data
    assert data["cidade"] == cidade
    assert "estado" in data

    assert "clima" in data
    clima = data["clima"]

    assert "condicao" in clima
    assert "min" in clima
    assert "max" in clima


@pytest.mark.parametrize("uf", UFs[:1])
def test_cidades(uf: str):
    response = client.get(f"/api/v1/cidades/{uf}?limite=5")
    assert response.status_code == 200

    data = response.json()
    assert "uf" in data
    assert isinstance(data["uf"], str)
    assert data["uf"].upper() == uf.upper()

    assert "cidades" in data
    cidades = data["cidades"]
    assert isinstance(cidades, list)

    assert len(cidades) <= 5
    assert len(cidades) == data["quantidade_retornada"]

    for cidade in cidades:
        assert "nome" in cidade
        assert isinstance(cidade["nome"], str)


def test_clima_invalido():
    response = client.get("/api/v1/clima/X")
    assert response.status_code == 400

    data = response.json()
    assert data["erro"] is True
    assert data["codigo"] == "NOME_INVALIDO"
    assert data["nome_informado"] == "X"


def test_clima_nao_encontrado():
    response = client.get("/api/v1/clima/CidadeInexistente")
    assert response.status_code == 404

    data = response.json()
    assert data["erro"] is True
    assert data["codigo"] == "CIDADE_NAO_ENCONTRADA"
    assert data["nome_informado"] == "CidadeInexistente"


def test_cidades_invalido():
    response = client.get("/api/v1/cidades/ceara")
    assert response.status_code == 400

    data = response.json()
    assert data["erro"] is True
    assert data["codigo"] == "SIGLA_UF_INVALIDA"
    assert data["sigla_uf_informada"] == "ceara"


def test_cidades_nao_encontrado():
    response = client.get("/api/v1/cidades/XX")
    assert response.status_code == 404

    data = response.json()
    assert data["erro"] is True
    assert data["codigo"] == "UF_NAO_ENCONTRADA"
    assert data["sigla_uf_informada"] == "XX"
