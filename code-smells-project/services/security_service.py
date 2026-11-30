"""Hash de senha e tokens assinados (HMAC-SHA256), apenas com stdlib/werkzeug."""
import base64
import hashlib
import hmac
import json
import time

from werkzeug.security import check_password_hash, generate_password_hash

from errors import UnauthorizedError

HASH_PREFIXES = ("scrypt:", "pbkdf2:")


def _b64encode(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64decode(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


class SecurityService:
    def __init__(self, secret_key, token_ttl_seconds):
        self._secret = secret_key.encode("utf-8")
        self._ttl = token_ttl_seconds

    # --- senhas ---
    @staticmethod
    def hash_password(raw_password):
        return generate_password_hash(raw_password)

    @staticmethod
    def is_legacy_password(stored):
        """Senhas gravadas em texto puro por versões anteriores do sistema."""
        return not stored.startswith(HASH_PREFIXES)

    def verify_password(self, stored, raw_password):
        if self.is_legacy_password(stored):
            return hmac.compare_digest(stored.encode("utf-8"), raw_password.encode("utf-8"))
        return check_password_hash(stored, raw_password)

    # --- tokens ---
    def _sign(self, payload_b64):
        return hmac.new(self._secret, payload_b64.encode("ascii"), hashlib.sha256).hexdigest()

    def issue_token(self, usuario_id):
        payload = {"uid": usuario_id, "exp": int(time.time()) + self._ttl}
        payload_b64 = _b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        return f"{payload_b64}.{self._sign(payload_b64)}"

    def verify_token(self, token):
        """Devolve o id do usuário do token ou levanta UnauthorizedError."""
        try:
            payload_b64, signature = token.split(".", 1)
            if not hmac.compare_digest(signature, self._sign(payload_b64)):
                raise ValueError("assinatura inválida")
            payload = json.loads(_b64decode(payload_b64))
            if payload["exp"] < time.time():
                raise UnauthorizedError("Token expirado")
            return int(payload["uid"])
        except UnauthorizedError:
            raise
        except (ValueError, KeyError, TypeError):
            raise UnauthorizedError("Token inválido")
