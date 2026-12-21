import pytest
from django.core.management import CommandError, call_command

from apps.accounts.models import User
from apps.core.models import SourceApplication


@pytest.mark.django_db
def test_seed_example_is_idempotent(settings):
    settings.DEBUG = True
    call_command("seed_example")
    call_command("seed_example")
    assert SourceApplication.objects.filter(slug="acme").count() == 1
    assert User.objects.filter(email="admin@hayqc.local", is_staff=True).count() == 1


@pytest.mark.django_db
def test_seed_example_refuses_without_debug(settings):
    settings.DEBUG = False
    with pytest.raises(CommandError):
        call_command("seed_example")
    assert not SourceApplication.objects.filter(slug="acme").exists()
