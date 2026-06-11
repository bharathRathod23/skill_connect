"""
SMS gateway abstraction for OTP delivery.

SMSGateway — protocol / abstract base.
FakeSMSGateway — in-memory test double; always issues the fixed sandbox OTP "654321".
RealSMSGateway — stub wired to a real SMS provider (configure in production).
"""
from abc import ABC, abstractmethod


SANDBOX_OTP = "654321"


class SMSGateway(ABC):
    @abstractmethod
    def send_otp(self, phone: str, otp: str) -> None:
        """Send the OTP to the given phone number."""


class FakeSMSGateway(SMSGateway):
    """In-memory fake — stores the last sent OTP for test assertions."""

    def __init__(self) -> None:
        self.last_sent_to: str | None = None
        self.last_otp: str | None = None
        self._sent: list[tuple[str, str]] = []

    def send_otp(self, phone: str, otp: str) -> None:
        self.last_sent_to = phone
        self.last_otp = otp
        self._sent.append((phone, otp))


class RealSMSGateway(SMSGateway):
    """
    Production adapter — wire to Twilio / MSG91 / etc. via env vars.

    In the sandbox project this is never called directly (FakeSMSGateway is
    injected in all tests); it exists to satisfy the pluggable interface
    contract and to serve as the template for a real integration.
    """

    def send_otp(self, phone: str, otp: str) -> None:  # pragma: no cover
        raise NotImplementedError(
            "Configure a real SMS provider (e.g. Twilio/MSG91) before calling RealSMSGateway."
        )
