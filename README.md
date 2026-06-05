# Pré-requisitos

- Python 3.10+

Pacotes de Python:
- FastAPI 
- Uvicorn
- Requests
- Pytest

# Instalação

`pip install -r requirements.txt`

# Execução

`uvicorn src.main:app --host localhost --port 3000`

ou

`bash run_api.sh`

# Testes

`PYTHONPATH=. pytest -v tests/test.py`

ou

`bash run_tests.sh`
