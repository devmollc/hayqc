from django.test import RequestFactory

from apps.core.ratelimit import client_ip


def test_client_ip_ignores_proxy_headers_unless_configured(settings):
    request = RequestFactory().get("/", HTTP_CF_CONNECTING_IP="1.2.3.4", HTTP_X_FORWARDED_FOR="5.6.7.8")
    settings.CLIENT_IP_HEADER = ""
    assert client_ip(request) == "127.0.0.1"
    settings.CLIENT_IP_HEADER = "HTTP_CF_CONNECTING_IP"
    assert client_ip(request) == "1.2.3.4"
