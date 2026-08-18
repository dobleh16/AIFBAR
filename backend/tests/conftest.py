"""Pytest configuration and shared fixtures."""
from __future__ import annotations

import os

import pytest

# Ensure test environment vars are set before any app imports
os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-test")
os.environ.setdefault("WHATSAPP_VERIFY_TOKEN", "test_verify_token")
os.environ.setdefault("WHATSAPP_APP_SECRET", "test_app_secret")
os.environ.setdefault("FIREBASE_SERVICE_ACCOUNT_PATH", "dummy.json")
os.environ.setdefault("FIREBASE_PROJECT_ID", "aifbar-test")
os.environ.setdefault("ENVIRONMENT", "development")
