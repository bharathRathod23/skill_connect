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
    Unconfigured placeholder. Set SKILLCONNECT_SMS_BACKEND to one of
    fake | msg91 | twilio — this class only exists so an unconfigured
    deployment fails loudly instead of silently never sending codes.
    """

    def send_otp(self, phone: str, otp: str) -> None:  # pragma: no cover
        raise NotImplementedError(
            "No SMS provider configured. Set SKILLCONNECT_SMS_BACKEND to "
            "'msg91' or 'twilio' (with credentials) — or 'fake' for sandbox."
        )


class SMSDeliveryError(Exception):
    """Raised when the SMS provider rejects or fails to deliver the OTP."""


class MSG91SMSGateway(SMSGateway):
    """MSG91 OTP API (popular Indian provider; supports DLT-registered
    templates). Requires MSG91_AUTH_KEY and a DLT-approved MSG91_TEMPLATE_ID
    with the ##OTP## variable."""

    def __init__(self, auth_key: str, template_id: str,
                 base_url: str = "https://control.msg91.com",
                 transport=None) -> None:
        import httpx
        if not auth_key or not template_id:
            raise ValueError("MSG91SMSGateway requires auth_key and template_id.")
        self._template_id = template_id
        self._client = httpx.Client(
            base_url=base_url,
            headers={"authkey": auth_key},
            timeout=10.0,
            transport=transport,
        )

    def send_otp(self, phone: str, otp: str) -> None:
        import httpx
        mobile = phone.lstrip("+")  # MSG91 wants 91XXXXXXXXXX
        try:
            resp = self._client.post(
                "/api/v5/otp",
                params={"template_id": self._template_id, "mobile": mobile, "otp": otp},
            )
        except httpx.HTTPError as exc:
            raise SMSDeliveryError(f"MSG91 request failed: {exc}") from exc
        if resp.status_code >= 400 or resp.json().get("type") == "error":
            raise SMSDeliveryError(f"MSG91 rejected the OTP send: {resp.text[:200]}")


class TwilioSMSGateway(SMSGateway):
    """Twilio Programmable SMS. Requires TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN and TWILIO_FROM_NUMBER."""

    def __init__(self, account_sid: str, auth_token: str, from_number: str,
                 base_url: str = "https://api.twilio.com",
                 transport=None) -> None:
        import httpx
        if not account_sid or not auth_token or not from_number:
            raise ValueError("TwilioSMSGateway requires account_sid, auth_token and from_number.")
        self._sid = account_sid
        self._from = from_number
        self._client = httpx.Client(
            base_url=base_url,
            auth=(account_sid, auth_token),
            timeout=10.0,
            transport=transport,
        )

    def send_otp(self, phone: str, otp: str) -> None:
        import httpx
        try:
            resp = self._client.post(
                f"/2010-04-01/Accounts/{self._sid}/Messages.json",
                data={
                    "To": phone,
                    "From": self._from,
                    "Body": f"{otp} is your SkillConnect verification code. "
                            "It expires in 10 minutes. Never share it.",
                },
            )
        except httpx.HTTPError as exc:
            raise SMSDeliveryError(f"Twilio request failed: {exc}") from exc
        if resp.status_code >= 400:
            raise SMSDeliveryError(f"Twilio rejected the OTP send: {resp.text[:200]}")
