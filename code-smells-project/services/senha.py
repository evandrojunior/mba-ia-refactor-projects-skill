"""KDF lenta com sal (PBKDF2, disponível em qualquer build do Python)."""
import re

from werkzeug.security import check_password_hash, generate_password_hash

METODO = "pbkdf2:sha256:600000"
_FORMATO_HASH = re.compile(r"^(pbkdf2|scrypt):[^$]+\$[^$]+\$[0-9a-f]+$")


def gerar_hash(senha):
    return generate_password_hash(senha, method=METODO)


def conferir(senha_hash, senha):
    return check_password_hash(senha_hash, senha)


def eh_hash(valor):
    return bool(_FORMATO_HASH.match(valor))
