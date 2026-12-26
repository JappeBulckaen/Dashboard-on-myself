from functools import lru_cache
from typing import Any
from urllib.parse import urlsplit

import jwt
from jwt import PyJWKClient

from app.config import get_settings


def get_auth0_runtime_config() -> dict[str, Any]:
    settings = get_settings()
    configured_domain = (settings.auth0_domain or "").strip().rstrip("/")
    if configured_domain.startswith("https://"):
        issuer = f"{configured_domain}/"
    elif configured_domain and "://" not in configured_domain:
        issuer = f"https://{configured_domain}/"
    else:
        issuer = ""

    parsed_issuer = urlsplit(issuer)
    valid_issuer = (
        parsed_issuer.scheme == "https"
        and bool(parsed_issuer.netloc)
        and parsed_issuer.path in ("", "/")
        and not parsed_issuer.query
        and not parsed_issuer.fragment
    )
    enabled = bool(
        valid_issuer and settings.auth0_client_id and settings.auth0_audience
    )
    return {
        "enabled": enabled,
        "domain": parsed_issuer.netloc if valid_issuer else None,
        "issuer": issuer if valid_issuer else None,
        "client_id": settings.auth0_client_id if enabled else None,
        "audience": settings.auth0_audience if enabled else None,
    }


@lru_cache(maxsize=4)
def get_jwks_client(issuer: str) -> PyJWKClient:
    return PyJWKClient(f"{issuer}.well-known/jwks.json", timeout=5)


def verify_access_token(
    token: str, issuer: str, audience: str, expected_client_id: str
) -> dict[str, Any]:
    signing_key = get_jwks_client(issuer).get_signing_key_from_jwt(token).key
    claims = jwt.decode(
        token,
        signing_key,
        algorithms=["RS256"],
        audience=audience,
        issuer=issuer,
        options={"require": ["exp", "iat", "sub", "iss", "aud"]},
    )
    authorized_client_id = claims.get("azp")
    if authorized_client_id is None:
        authorized_client_id = claims.get("client_id")
    if authorized_client_id != expected_client_id:
        raise jwt.InvalidTokenError("Token was not issued to the configured client")

    subject = claims.get("sub")
    if not isinstance(subject, str) or not subject or len(subject) > 255:
        raise jwt.InvalidTokenError("Token subject is missing or invalid")
    return claims
