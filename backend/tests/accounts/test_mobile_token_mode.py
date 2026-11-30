"""Mobile token mode (spec 009-mobile-token-auth).

Native clients that send `X-Client: mobile` get the refresh token in JSON bodies instead of the
httpOnly cookie (Constitution III, v1.3.0). Web behaviour is covered, unchanged, by the existing
test_login / test_refresh / test_logout modules.
"""

import pytest

from tests.factories import UserFactory

pytestmark = pytest.mark.django_db

MOBILE = {"HTTP_X_CLIENT": "mobile"}
PASSWORD = "a-strong-password-1"


def _mobile_login(api_client, email="ama@example.com"):
    UserFactory(email=email, password=PASSWORD)
    return api_client.post(
        "/api/auth/login", {"email": email, "password": PASSWORD}, format="json", **MOBILE
    )


def test_mobile_login_returns_refresh_in_body_and_sets_no_cookie(api_client, settings):
    response = _mobile_login(api_client)

    assert response.status_code == 200
    assert response.data["access"]
    assert response.data["refresh"]
    assert response.data["user"]["email"] == "ama@example.com"
    assert settings.REFRESH_TOKEN_COOKIE_NAME not in response.cookies


def test_mobile_header_value_is_case_insensitive(api_client, settings):
    UserFactory(email="ama@example.com", password=PASSWORD)
    response = api_client.post(
        "/api/auth/login",
        {"email": "ama@example.com", "password": PASSWORD},
        format="json",
        HTTP_X_CLIENT="Mobile",
    )

    assert "refresh" in response.data
    assert settings.REFRESH_TOKEN_COOKIE_NAME not in response.cookies


def test_mobile_register_customer_returns_refresh_in_body(api_client, settings):
    response = api_client.post(
        "/api/auth/register/customer",
        {"name": "Ama Owusu", "email": "ama@example.com", "password": PASSWORD},
        format="json",
        **MOBILE,
    )

    assert response.status_code == 201
    assert response.data["refresh"]
    assert settings.REFRESH_TOKEN_COOKIE_NAME not in response.cookies


def test_mobile_register_vendor_returns_refresh_in_body(api_client, settings):
    response = api_client.post(
        "/api/auth/register/vendor",
        {
            "name": "Kofi Mensah",
            "email": "kofi@example.com",
            "password": PASSWORD,
            "shop_name": "Kofi's Electronics",
        },
        format="json",
        **MOBILE,
    )

    assert response.status_code == 201
    assert response.data["refresh"]
    assert response.data["shops"][0]["status"] == "PENDING"
    assert settings.REFRESH_TOKEN_COOKIE_NAME not in response.cookies


def test_mobile_refresh_rotates_and_old_token_is_rejected(api_client, settings):
    original = _mobile_login(api_client).data["refresh"]

    first = api_client.post("/api/auth/refresh", {"refresh": original}, format="json", **MOBILE)

    assert first.status_code == 200
    assert first.data["access"]
    assert first.data["refresh"]
    assert first.data["refresh"] != original
    assert settings.REFRESH_TOKEN_COOKIE_NAME not in first.cookies

    reused = api_client.post("/api/auth/refresh", {"refresh": original}, format="json", **MOBILE)
    assert reused.status_code == 401

    rotated = api_client.post(
        "/api/auth/refresh", {"refresh": first.data["refresh"]}, format="json", **MOBILE
    )
    assert rotated.status_code == 200


def test_mobile_refresh_without_body_token_is_rejected(api_client):
    response = api_client.post("/api/auth/refresh", {}, format="json", **MOBILE)

    assert response.status_code == 401
    assert response.data["detail"] == "Refresh token missing."


def test_mobile_logout_blacklists_body_token(api_client):
    refresh = _mobile_login(api_client).data["refresh"]

    logout = api_client.post("/api/auth/logout", {"refresh": refresh}, format="json", **MOBILE)
    assert logout.status_code == 204

    after = api_client.post("/api/auth/refresh", {"refresh": refresh}, format="json", **MOBILE)
    assert after.status_code == 401


def test_mobile_logout_with_missing_or_invalid_token_is_a_harmless_no_op(api_client):
    assert api_client.post("/api/auth/logout", {}, format="json", **MOBILE).status_code == 204
    assert (
        api_client.post(
            "/api/auth/logout", {"refresh": "not-a-token"}, format="json", **MOBILE
        ).status_code
        == 204
    )


def test_modes_do_not_mix_cookie_is_ignored_in_mobile_mode(api_client, settings):
    """A web login sets the cookie; a mobile-mode refresh must not fall back to it."""
    UserFactory(email="ama@example.com", password=PASSWORD)
    web_login = api_client.post(
        "/api/auth/login", {"email": "ama@example.com", "password": PASSWORD}, format="json"
    )
    assert settings.REFRESH_TOKEN_COOKIE_NAME in web_login.cookies
    assert "refresh" not in web_login.data

    response = api_client.post("/api/auth/refresh", {}, format="json", **MOBILE)
    assert response.status_code == 401


def test_web_refresh_still_uses_cookie_and_never_returns_refresh_in_body(api_client, settings):
    UserFactory(email="ama@example.com", password=PASSWORD)
    api_client.post(
        "/api/auth/login", {"email": "ama@example.com", "password": PASSWORD}, format="json"
    )

    response = api_client.post("/api/auth/refresh")

    assert response.status_code == 200
    assert "refresh" not in response.data
    assert settings.REFRESH_TOKEN_COOKIE_NAME in response.cookies
