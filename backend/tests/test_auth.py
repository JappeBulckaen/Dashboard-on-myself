from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
import pytest
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives.asymmetric import rsa

from app import auth
from app.db import get_db
from app.main import app
from app.models import User


class FakeSigningKey:
    def __init__(self, key):
        self.key = key


class FakeJwksClient:
    def __init__(self, key):
        self.key = key

    def get_signing_key_from_jwt(self, token: str) -> FakeSigningKey:
        return FakeSigningKey(self.key)


@pytest.fixture
def signing_keys():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return private_key, private_key.public_key()


def signed_token(
    private_key,
    audience: str = "dashboard-api",
    authorized_client: Optional[str] = "dashboard-spa",
    client_claim: str = "azp",
) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "iss": "https://dashboard-test.auth0.com/",
        "aud": audience,
        "sub": "auth0|test-user",
        "iat": now,
        "exp": now + timedelta(minutes=5),
    }
    if authorized_client is not None:
        claims[client_claim] = authorized_client
    return jwt.encode(claims, private_key, algorithm="RS256")


def test_verified_subject_is_mapped_to_a_user_and_scoped_records(
    monkeypatch: pytest.MonkeyPatch, signing_keys, db_session
) -> None:
    private_key, public_key = signing_keys
    issuer = "https://dashboard-test.auth0.com/"
    monkeypatch.setattr(
        auth, "get_jwks_client", lambda value: FakeJwksClient(public_key)
    )
    monkeypatch.setattr(
        "app.main.get_auth0_runtime_config",
        lambda: {
            "enabled": True,
            "issuer": issuer,
            "audience": "dashboard-api",
            "client_id": "dashboard-spa",
        },
    )

    def override_get_db():
        yield db_session

    monkeypatch.setitem(app.dependency_overrides, get_db, override_get_db)
    token = signed_token(private_key)
    with TestClient(app) as client:
        response = client.get(
            "/api/domains",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 200
    assert len(response.json()) == 6
    user = db_session.query(User).filter_by(
        auth0_issuer=issuer,
        auth0_subject="auth0|test-user",
    ).one()
    assert user.email is None


def test_verify_access_token_accepts_expected_issuer_and_audience(
    monkeypatch: pytest.MonkeyPatch, signing_keys
) -> None:
    private_key, public_key = signing_keys
    monkeypatch.setattr(
        auth, "get_jwks_client", lambda issuer: FakeJwksClient(public_key)
    )

    claims = auth.verify_access_token(
        signed_token(private_key),
        "https://dashboard-test.auth0.com/",
        "dashboard-api",
        "dashboard-spa",
    )

    assert claims["sub"] == "auth0|test-user"


def test_verify_access_token_rejects_wrong_audience(
    monkeypatch: pytest.MonkeyPatch, signing_keys
) -> None:
    private_key, public_key = signing_keys
    monkeypatch.setattr(
        auth, "get_jwks_client", lambda issuer: FakeJwksClient(public_key)
    )

    with pytest.raises(jwt.InvalidAudienceError):
        auth.verify_access_token(
            signed_token(private_key, audience="another-api"),
            "https://dashboard-test.auth0.com/",
            "dashboard-api",
            "dashboard-spa",
        )


def test_verify_access_token_rejects_another_client(
    monkeypatch: pytest.MonkeyPatch, signing_keys
) -> None:
    private_key, public_key = signing_keys
    monkeypatch.setattr(
        auth, "get_jwks_client", lambda issuer: FakeJwksClient(public_key)
    )

    with pytest.raises(jwt.InvalidTokenError, match="configured client"):
        auth.verify_access_token(
            signed_token(private_key, authorized_client="another-spa"),
            "https://dashboard-test.auth0.com/",
            "dashboard-api",
            "dashboard-spa",
        )


def test_verify_access_token_accepts_rfc9068_client_id_claim(
    monkeypatch: pytest.MonkeyPatch, signing_keys
) -> None:
    private_key, public_key = signing_keys
    monkeypatch.setattr(
        auth, "get_jwks_client", lambda issuer: FakeJwksClient(public_key)
    )

    claims = auth.verify_access_token(
        signed_token(private_key, client_claim="client_id"),
        "https://dashboard-test.auth0.com/",
        "dashboard-api",
        "dashboard-spa",
    )

    assert claims["client_id"] == "dashboard-spa"


def test_verify_access_token_rejects_missing_client_claim(
    monkeypatch: pytest.MonkeyPatch, signing_keys
) -> None:
    private_key, public_key = signing_keys
    monkeypatch.setattr(
        auth, "get_jwks_client", lambda issuer: FakeJwksClient(public_key)
    )

    with pytest.raises(jwt.InvalidTokenError, match="configured client"):
        auth.verify_access_token(
            signed_token(private_key, authorized_client=None),
            "https://dashboard-test.auth0.com/",
            "dashboard-api",
            "dashboard-spa",
        )


def test_verify_access_token_rejects_non_rs256_algorithm(
    monkeypatch: pytest.MonkeyPatch, signing_keys
) -> None:
    private_key, public_key = signing_keys
    monkeypatch.setattr(
        auth, "get_jwks_client", lambda issuer: FakeJwksClient(public_key)
    )
    token = jwt.encode(
        {
            "iss": "https://dashboard-test.auth0.com/",
            "aud": "dashboard-api",
            "sub": "auth0|test-user",
            "azp": "dashboard-spa",
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        "shared-secret-for-hmac-algorithm-test",
        algorithm="HS256",
    )

    with pytest.raises(jwt.InvalidAlgorithmError):
        auth.verify_access_token(
            token,
            "https://dashboard-test.auth0.com/",
            "dashboard-api",
            "dashboard-spa",
        )
