import pytest
import requests
from campuspay.exceptions import (
    InsufficientFundsError,
    MissingApiKeyError,
    NotificationFailedError,
)
from campuspay.service import PaymentService


class DummyResponse:
    def __init__(self, status_code: int = 200, json_data: dict = None):
        self.status_code = status_code
        self._json_data = json_data or {"status": "ok"}

    def json(self):
        return self._json_data


# Task 3.1: Environment Variable Mocking

def test_notification_missing_api_key_raises(monkeypatch, empty_repo):

    monkeypatch.delenv("CAMPUSPAY_API_KEY", raising=False)

    service = PaymentService(empty_repo)

    with pytest.raises(MissingApiKeyError):
        service.send_payment_notification(
            "alice.epita", 1000, "Coffee"
        )


# Task 3.2: HTTP Network Mocking

def test_notification_success_mocked(monkeypatch, empty_repo):

    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_key_123")

    def fake_post(url, headers, json, timeout):
        assert "Bearer test_secret_key_123" in headers.get("Authorization", "")
        assert json["student_id"] == "alice.epita"

        return DummyResponse(status_code=200)

    monkeypatch.setattr(requests, "post", fake_post)

    service = PaymentService(empty_repo)

    result = service.send_payment_notification(
        "alice.epita", 1500, "Cafeteria lunch"
    )

    assert result is True


def test_notification_network_failure_handled(monkeypatch, empty_repo):

    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")

    def fake_failing_post(url, headers, json, timeout):
        raise requests.exceptions.ConnectionError(
            "DNS failure: host unreachable"
        )

    monkeypatch.setattr(requests, "post", fake_failing_post)

    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="unreachable"):
        service.send_payment_notification(
            "alice.epita", 1500, "Cafeteria lunch"
        )


def test_notification_http_500_raises(monkeypatch, empty_repo):

    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")

    monkeypatch.setattr(
        requests,
        "post",
        lambda *a, **k: DummyResponse(status_code=500)
    )

    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="500"):
        service.send_payment_notification(
            "alice.epita", 500, "Coffee"
        )


# Task 3.3: End-to-End Payment Tests

def test_pay_with_discount_success(monkeypatch, funded_repo):

    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")

    monkeypatch.setattr(
        requests,
        "post",
        lambda *a, **k: DummyResponse(status_code=200)
    )

    service = PaymentService(funded_repo)

    charged = service.pay_with_discount(
        "alice.epita", 1000, "Algorithms Book"
    )

    assert charged == 800

    assert funded_repo.get_wallet("alice.epita").balance_cents == 4200


def test_pay_with_discount_insufficient_funds_raises(monkeypatch, funded_repo):

    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")

    service = PaymentService(funded_repo)

    with pytest.raises(InsufficientFundsError):
        service.pay_with_discount(
            "bob.epita", 5000, "Computer monitor"
        )

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000