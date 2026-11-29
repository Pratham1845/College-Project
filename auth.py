"""HR authentication helpers for the Streamlit application."""

import os
import tomllib
from collections.abc import Mapping
from getpass import getpass
from pathlib import Path

import bcrypt
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def hash_password(password: str) -> str:
    """Hash a password using bcrypt so plaintext is never stored."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Return True only when the password matches the stored hash."""
    if not password or not password_hash:
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, bcrypt.BcryptError):
        return False


def get_hr_credentials():
    """Read demo HR credentials from environment variables."""
    username = os.getenv("HR_USERNAME", "").strip()
    password_hash = os.getenv("HR_PASSWORD_HASH", "").strip()
    plaintext_demo_password = os.getenv("HR_DEMO_PASSWORD", "").strip()

    if not username or not password_hash:
        try:
            hr_secrets = st.secrets.get("hr", {})
        except StreamlitSecretNotFoundError:
            hr_secrets = {}
        if isinstance(hr_secrets, Mapping):
            username = username or str(hr_secrets.get("username", "")).strip()
            password_hash = password_hash or str(
                hr_secrets.get("password_hash", "")
            ).strip()

    if not username or not password_hash:
        secrets_path = Path(__file__).resolve().parent / ".streamlit" / "secrets.toml"
        if secrets_path.exists():
            try:
                with secrets_path.open("rb") as secrets_file:
                    secrets = tomllib.load(secrets_file)
                hr_secrets = secrets.get("hr", {})
                username = username or str(hr_secrets.get("username", "")).strip()
                password_hash = password_hash or str(
                    hr_secrets.get("password_hash", "")
                ).strip()
            except (OSError, tomllib.TOMLDecodeError):
                pass

    if not username:
        username = "demo.hr"

    if not password_hash and plaintext_demo_password:
        password_hash = hash_password(plaintext_demo_password)

    return username, password_hash


def setup_demo_account():
    """Interactive setup command that prints environment-variable commands."""
    username = input("HR username [demo.hr]: ").strip() or "demo.hr"
    password = getpass("New HR password: ")
    confirmation = getpass("Confirm HR password: ")

    if len(password) < 8:
        raise ValueError("The password must contain at least 8 characters.")
    if password != confirmation:
        raise ValueError("Password and confirmation did not match.")

    password_hash = hash_password(password)
    print("\nSet these environment variables before starting Streamlit:")
    print(f'$env:HR_USERNAME="{username}"')
    print(f'$env:HR_PASSWORD_HASH="{password_hash}"')
    print("\nThen run:")
    print(".\\venv\\Scripts\\streamlit.exe run app.py")


if __name__ == "__main__":
    setup_demo_account()
