"""
Firestore client — initialised once at startup and reused across the app.
Supports both local service account file and Cloud Run (base64 env var).
"""
from __future__ import annotations

import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore_v1 import AsyncClient

from app.config import get_settings

_db: AsyncClient | None = None


def init_firestore() -> None:
    """Initialise Firebase Admin SDK and Firestore.  Call once on app startup."""
    global _db
    if firebase_admin._apps:
        return  # already initialised (e.g. during tests)

    settings = get_settings()
    cred_dict = settings.get_firebase_credentials_dict()
    cred = credentials.Certificate(cred_dict)
    firebase_admin.initialize_app(cred, {"projectId": settings.firebase_project_id})
    _db = firestore.AsyncClient(project=settings.firebase_project_id)


def get_db() -> AsyncClient:
    """Return the Firestore async client.  Raises if not initialised."""
    if _db is None:
        raise RuntimeError("Firestore not initialised. Call init_firestore() first.")
    return _db
