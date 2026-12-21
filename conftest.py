import pytest


@pytest.fixture(autouse=True)
def _test_settings(settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    # CACHES is left alone: the DB cache rolls back with each test's transaction,
    # unlike LocMemCache, which leaked entries between tests.


@pytest.fixture
def source_app(db):
    from apps.core.models import SourceApplication

    return SourceApplication.objects.create(name="Appsfolio", slug="appsfolio-test")


@pytest.fixture
def staff_user(db):
    from apps.accounts.models import User

    return User.objects.create_user(email="agent@example.com", password="x", is_staff=True)
