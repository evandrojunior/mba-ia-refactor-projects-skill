"""Pacote `database`: reexporta a API pública da camada de dados.

Reexportar daqui resolve o problema de *shadowing* do projeto original: com
`database/__init__.py` vazio, `from database import get_db` falhava porque o
pacote `database/` cobria o módulo `database.py`. Agora a fonte de verdade é
`database/db.py` e a API é estável.
"""
from database.db import close_db, connect, get_db, init_db

__all__ = ["connect", "get_db", "close_db", "init_db"]
