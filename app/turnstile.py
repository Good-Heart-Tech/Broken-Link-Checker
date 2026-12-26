# SPDX-License-Identifier: AGPL-3.0-or-later
"""Cloudflare Turnstile: a captcha that most visitors never notice. The server checks every token with Cloudflare."""
from app import config
from app.net.safe_fetch import post_form

VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"


async def passed(token: str, ip: str) -> bool:
    secret = config.CONFIG.turnstile_secret_key
    if not secret:
        return True  # not configured (local development)
    if not token:
        return False
    answer = await post_form(VERIFY_URL, {"secret": secret, "response": token, "remoteip": ip})
    return bool(answer.get("success"))
