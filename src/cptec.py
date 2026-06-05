import requests

from .error import CustomHTTPException


class Cptec:
    BASE_URL = "https://brasilapi.com.br/api/cptec/v1"

    @classmethod
    def external_api_error(cls):
        return CustomHTTPException(
            body={
                "erro": True,
                "codigo": "SERVICO_EXTERNO_INDISPONIVEL",
                "mensagem": "Não foi possível obter dados do serviço externo. Tente novamente em alguns instantes",
                "servico": "CPTEC",
            },
            status_code=503,
        )

    @classmethod
    def cidade_nao_encontrada_error(cls, nome_cidade: str):
        return CustomHTTPException(
            body={
                "erro": True,
                "codigo": "CIDADE_NAO_ENCONTRADA",
                "mensagem": "Nenhuma cidade encontrada com o nome informado",
                "nome_informado": nome_cidade,
            },
            status_code=404,
        )

    @classmethod
    def previsao_nao_encontrada_error(cls, id_cidade: str, nome_cidade: str):
        return CustomHTTPException(
            body={
                "erro": True,
                "codigo": "PREVISAO_NAO_ENCONTRADA",
                "mensagem": "Nenhuma previsão encontrada para a cidade informada",
                "id_cidade_informada": id_cidade,
                "nome_cidade_informada": nome_cidade,
            },
            status_code=404,
        )

    @classmethod
    def check_response_cidade(cls, response, nome_cidade: str):
        if response.status_code == 200:
            return
        elif response.status_code == 404:
            raise cls.cidade_nao_encontrada_error(nome_cidade)
        else:
            raise cls.external_api_error()

    @classmethod
    def check_response_previsao(cls, response, id_cidade: str, nome_cidade: str):
        if response.status_code == 200:
            return
        elif response.status_code == 404:
            raise cls.previsao_nao_encontrada_error(id_cidade, nome_cidade)
        else:
            raise cls.external_api_error()

    @classmethod
    def check_nome_cidade(cls, nome_cidade: str):
        if len(nome_cidade) < 2:
            raise CustomHTTPException(
                body={
                    "erro": True,
                    "codigo": "NOME_INVALIDO",
                    "mensagem": "O nome da cidade deve conter pelo menos 2 caracteres",
                    "nome_informado": nome_cidade,
                },
                status_code=400,
            )

    @classmethod
    def health_check(cls):
        url = f"{cls.BASE_URL}/cidade/fortaleza"

        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return {"status": "ok"}
            else:
                return {"status": "error"}
        except Exception:
            return {"status": "error"}

    @classmethod
    def buscar_cidade(cls, nome_cidade: str):
        cls.check_nome_cidade(nome_cidade)
        url = f"{cls.BASE_URL}/cidade/{nome_cidade}"

        response = requests.get(url)
        cls.check_response_cidade(response, nome_cidade)

        cidade = response.json()[0]
        return cidade

    @classmethod
    def buscar_previsao_id(cls, id_cidade: int, nome_cidade: str):
        url = f"{cls.BASE_URL}/clima/previsao/{id_cidade}"

        response = requests.get(url)
        cls.check_response_previsao(response, str(id_cidade), nome_cidade)

        previsao = response.json()
        previsao["clima"] = previsao["clima"][0]

        return previsao

    @classmethod
    def buscar_previsao_nome(cls, nome_cidade: str):
        cidade = cls.buscar_cidade(nome_cidade)

        previsao = cls.buscar_previsao_id(cidade["id"], cidade["nome"])
        return previsao
