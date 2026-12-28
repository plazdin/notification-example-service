"""
Generates key used for user passwords sign.
Use intended for dev porpuses only.

Real key is hidden in Monte Myōboku.
"""

from cryptography.fernet import Fernet


def generate_key() -> None:
    key = Fernet.generate_key()
    with open("example_secret.key", "wb") as key_file:
        key_file.write(key)


generate_key()
