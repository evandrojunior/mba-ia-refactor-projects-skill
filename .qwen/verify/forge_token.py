#!/usr/bin/env python3
"""Forge de tokens HMAC-SHA256 para casos adversariais.

Uso: python3 forge_token.py <segredo> <sub> <role_ou_tipo> <exp_delta_segundos> [hex|b64url]

- Formato do body: base64url com padding (o formato nativo dos apps Python;
  o Node aceita body com padding porque assina/verifica a string exata).
- Assinatura: `hex` = hexdigest (formato dos apps Python/Flask);
  `b64url` = base64url sem padding (formato do ecommerce-api-legacy/Node).
- Delta negativo = token já expirado.
"""
import base64
import hashlib
import hmac
import json
import sys
import time


def main() -> None:
    secret, sub, role, delta = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
    sig_format = sys.argv[5] if len(sys.argv) > 5 else "hex"
    agora = int(time.time())
    # Payload com sub/role|tipo/iat/exp: cobre os três apps com um só forjador.
    payload = {"sub": sub, "role": role, "tipo": role, "iat": agora, "exp": agora + delta}
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()
    digest = hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest()
    if sig_format == "b64url":
        sig = base64.urlsafe_b64encode(digest).decode().rstrip("=")
    else:
        sig = digest.hex()
    print(f"{body}.{sig}")


if __name__ == "__main__":
    main()