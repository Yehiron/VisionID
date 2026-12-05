"""Adaptador SMTP con un servidor falso: no se envía correo real en las pruebas."""

from email.message import EmailMessage as MimeMessage
from typing import Any, ClassVar

import pytest

from sara.shared import email as email_module
from sara.shared.email import EmailMessage, InMemoryEmailSender, SmtpEmailSender


class FakeSmtp:
    instances: ClassVar[list["FakeSmtp"]] = []

    def __init__(self, host: str, port: int, timeout: float) -> None:
        self.address = (host, port, timeout)
        self.calls: list[str] = []
        self.sent: list[MimeMessage] = []
        FakeSmtp.instances.append(self)

    def __enter__(self) -> "FakeSmtp":
        return self

    def __exit__(self, *_: Any) -> None:
        self.calls.append("quit")

    def starttls(self) -> None:
        self.calls.append("starttls")

    def login(self, user: str, password: str) -> None:
        self.calls.append(f"login:{user}")

    def send_message(self, message: MimeMessage) -> None:
        self.sent.append(message)


@pytest.fixture(autouse=True)
def fake_smtp(monkeypatch: pytest.MonkeyPatch) -> None:
    FakeSmtp.instances = []
    monkeypatch.setattr(email_module.smtplib, "SMTP", FakeSmtp)


MESSAGE = EmailMessage(to="ana@demo.test", subject="Asunto", text="Cuerpo")


def test_envio_simple_sin_tls_ni_autenticacion() -> None:
    SmtpEmailSender("mailpit", 1025, "SARA <no@sara.local>").send(MESSAGE)
    smtp = FakeSmtp.instances[0]
    assert smtp.address == ("mailpit", 1025, 10.0)
    assert smtp.calls == ["quit"]
    sent = smtp.sent[0]
    assert sent["To"] == "ana@demo.test"
    assert sent["From"] == "SARA <no@sara.local>"
    assert sent["Subject"] == "Asunto"
    assert sent.get_content().strip() == "Cuerpo"


def test_starttls_y_login_cuando_se_configuran() -> None:
    sender = SmtpEmailSender("smtp.example", 587, "no@x", starttls=True, username="u", password="p")
    sender.send(MESSAGE)
    assert FakeSmtp.instances[0].calls == ["starttls", "login:u", "quit"]


def test_buzon_en_memoria() -> None:
    box = InMemoryEmailSender()
    box.send(MESSAGE)
    assert box.outbox == [MESSAGE]
