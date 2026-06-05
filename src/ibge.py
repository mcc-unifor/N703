import requests

from .error import CustomHTTPException


class Ibge:
    BASE_URL = "https://brasilapi.com.br/api/ibge"

    @classmethod
    def external_api_error(cls):
        return CustomHTTPException(
            body={
                "erro": True,
                "codigo": "ERRO_API_EXTERNA",
                "mensagem": "Ocorreu um erro ao consultar a API externa. Por favor, tente novamente mais tarde.",
            },
            status_code=502,
        )

    @classmethod
    def uf_nao_encontrada_error(cls, sigla_estado: str):
        return CustomHTTPException(
            body={
                "erro": True,
                "codigo": "UF_NAO_ENCONTRADA",
                "mensagem": "Estado com a sigla informada não foi encontrado",
                "sigla_uf_informada": sigla_estado,
            },
            status_code=404,
        )

    @classmethod
    def sigla_invalida_error(cls, sigla_estado: str):
        return CustomHTTPException(
            body={
                "erro": True,
                "codigo": "SIGLA_UF_INVALIDA",
                "mensagem": "A sigla do estado deve conter exatamente 2 letras",
                "sigla_uf_informada": sigla_estado,
            },
            status_code=400,
        )

    @classmethod
    def checar_sigla(cls, sigla_estado: str):
        if len(sigla_estado) != 2 or not sigla_estado.isalpha():
            raise cls.sigla_invalida_error(sigla_estado)

    @classmethod
    def health_check(cls):
        url = f"{cls.BASE_URL}/municipios/v1/ce"

        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return {"status": "ok"}
            else:
                return {"status": "error"}
        except Exception:
            return {"status": "error"}

    @classmethod
    def listar_cidades_estado(cls, sigla_estado: str):
        cls.checar_sigla(sigla_estado)
        url = f"{cls.BASE_URL}/municipios/v1/{sigla_estado}"

        response = requests.get(url)

        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise cls.uf_nao_encontrada_error(sigla_estado)
        else:
            raise cls.external_api_error()
