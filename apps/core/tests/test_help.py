import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_help_page_explains_the_testbench_and_connecting_claude(client, staff_user):
    """The MCP command is built from the host being viewed, so each deployment shows its own URL."""
    client.force_login(staff_user)
    response = client.get("/help/")
    assert response.status_code == 200
    body = response.content.decode()
    assert 'id="testbench"' in body and 'id="mcp"' in body
    assert "claude mcp add --scope user --transport http hayqc http://testserver/mcp" in body
    assert f'href="{reverse("testbench:tokens")}"' in body


def test_help_page_forbidden_for_non_staff(client, django_user_model):
    user = django_user_model.objects.create_user(email="c@example.com", password="x")
    client.force_login(user)
    assert client.get("/help/").status_code == 403
