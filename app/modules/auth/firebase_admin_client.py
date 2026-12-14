
from pathlib import Path
import base64
import binascii
import json
from typing import Any

import firebase_admin
from firebase_admin import auth, credentials

from app.core.config import get_settings


def initialize_firebase_admin() -> None:
    """Initialize Firebase Admin app once using service account credentials."""

    if firebase_admin._apps:
        return

    settings = get_settings()

    if settings.firebase_service_account_b64:
        try:
            decoded = base64.b64decode(
                settings.firebase_service_account_b64.strip(),
                validate=True,
            ).decode("utf-8")

            service_account_info = json.loads(decoded)

        except (binascii.Error, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuntimeError(
                "Invalid Firebase Base64 service account credentials."
            ) from exc

        cred = credentials.Certificate(service_account_info)

    elif settings.firebase_service_account_json:
        try:
            service_account_info = json.loads(
                settings.firebase_service_account_json
            )
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                "Invalid Firebase service account JSON credentials."
            ) from exc

        cred = credentials.Certificate(service_account_info)

    else:
        cert_path = Path(settings.firebase_service_account_path)

        if not cert_path.exists():
            raise RuntimeError(
                "Firebase service account credentials are missing. "
                "Configure FIREBASE_SERVICE_ACCOUNT_B64, "
                "FIREBASE_SERVICE_ACCOUNT_JSON, or "
                "FIREBASE_SERVICE_ACCOUNT_PATH."
            )

        cred = credentials.Certificate(str(cert_path))

    firebase_admin.initialize_app(cred)


def verify_id_token(id_token: str) -> dict[str, Any]:
    """Verify Firebase authentication ID token."""
    initialize_firebase_admin()
    return auth.verify_id_token(id_token)
