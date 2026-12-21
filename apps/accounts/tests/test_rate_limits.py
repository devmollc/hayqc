import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_staff_login_is_capped_per_address(client):
    url = reverse("accounts:login")
    codes = [
        client.post(url, {"username": "admin@example.com", "password": "guess"}, REMOTE_ADDR=f"10.0.0.{i}").status_code
        for i in range(11)
    ]
    assert codes[:10] == [200] * 10
    assert codes[10] == 429


def test_password_reset_is_capped_per_ip(client):
    url = reverse("accounts:password_reset")
    codes = [client.post(url, {"email": f"u{i}@example.com"}).status_code for i in range(6)]
    assert codes[:5] == [302] * 5
    assert codes[5] == 429


def test_admin_login_goes_through_the_limited_form(client):
    res = client.get("/admin/login/?next=/admin/")
    assert res.status_code == 302
    assert res["Location"] == reverse("accounts:login") + "?next=/admin/"
