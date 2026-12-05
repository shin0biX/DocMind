"""Outbound transactional email.

Three providers behind one call: SMTP, the Resend HTTP API, and a console provider that
keeps messages in memory so verification and password-reset links are usable (and testable)
before any mail account exists. Nothing here raises into a request: a failed send returns
False and the caller decides what to tell the user, because "we could not send the mail"
must never reveal whether an account exists.
"""

from __future__ import annotations

import asyncio
import logging
import smtplib
from email.message import EmailMessage

import httpx
from app.config import settings

logger = logging.getLogger(__name__)

RESEND_ENDPOINT = "https://api.resend.com/emails"
OUTBOX_LIMIT = 50
# Last messages the console provider produced, newest last. Development and tests only.
OUTBOX: list[dict[str, str]] = []


def delivery_enabled() -> bool:
    """True when some provider can actually deliver a message."""
    provider = settings.email_provider
    if provider == "console":
        return True
    if provider == "smtp":
        return bool(settings.smtp_host)
    if provider == "resend":
        return bool(settings.resend_api_key)
    return False


def reset_link(token: str) -> str:
    return f"{settings.app_base_url.rstrip('/')}/?reset={token}"


def verify_link(token: str) -> str:
    return f"{settings.app_base_url.rstrip('/')}/?verify={token}"


def _build(to: str, subject: str, text: str) -> EmailMessage:
    message = EmailMessage()
    message["From"] = settings.email_from
    message["To"] = to
    message["Subject"] = subject
    message.set_content(text)
    return message


def _send_smtp(message: EmailMessage) -> None:
    assert settings.smtp_host
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as conn:
        if settings.smtp_starttls:
            conn.starttls()
        if settings.smtp_username:
            conn.login(settings.smtp_username, settings.smtp_password or "")
        conn.send_message(message)


async def _send_resend(to: str, subject: str, text: str) -> bool:
    async with httpx.AsyncClient(timeout=20.0) as client:
        res = await client.post(
            RESEND_ENDPOINT,
            headers={"Authorization": f"Bearer {settings.resend_api_key}"},
            json={"from": settings.email_from, "to": [to], "subject": subject, "text": text},
        )
    if res.status_code >= 400:
        logger.warning("email_send_failed provider=resend status=%s body=%s", res.status_code, res.text[:200])
        return False
    return True


async def send_email(to: str, subject: str, text: str) -> bool:
    """Send one message. Returns False when the provider is unset or the send failed."""
    provider = settings.email_provider
    try:
        if provider == "console":
            OUTBOX.append({"to": to, "subject": subject, "text": text})
            del OUTBOX[:-OUTBOX_LIMIT]
            # Warning level, not info: this provider only ever runs in development, the link has
            # to be reachable somewhere without a mail account, and default logging setups drop
            # INFO from application loggers.
            logger.warning("email_console to=%s subject=%s\n%s", to, subject, text)
            return True
        if provider == "resend":
            if not settings.resend_api_key:
                return False
            return await _send_resend(to, subject, text)
        if provider == "smtp":
            if not settings.smtp_host:
                return False
            await asyncio.to_thread(_send_smtp, _build(to, subject, text))
            return True
    except Exception:
        logger.warning("email_send_failed provider=%s", provider, exc_info=True)
        return False
    logger.warning("email_delivery_not_configured")
    return False


async def send_password_reset(to: str, token: str, ttl_minutes: int) -> bool:
    return await send_email(
        to,
        "Reset your DocMind password",
        (
            f"Someone asked to reset the password for {to}.\n\n"
            f"Open this link to choose a new password:\n{reset_link(token)}\n\n"
            f"The link expires in {ttl_minutes} minutes and can be used once. "
            "If you did not ask for this, ignore this email and nothing changes."
        ),
    )


async def send_email_verification(to: str, token: str, ttl_minutes: int) -> bool:
    return await send_email(
        to,
        "Verify your DocMind email",
        (
            f"Confirm that {to} belongs to you by opening this link:\n{verify_link(token)}\n\n"
            f"The link expires in {ttl_minutes // 60} hours. "
            "Your library works either way; verifying means password reset can reach you."
        ),
    )
