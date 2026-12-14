
import os
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


# Encryption configuration
SALT_LENGTH = 16
NONCE_LENGTH = 12
KEY_LENGTH = 32
ITERATIONS = 600_000

# Project output directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENCRYPTED_DIR = PROJECT_ROOT / "uploads" / "encrypted_files"


def derive_key(password, salt):
    """Derive a 256-bit encryption key from a password and salt."""

    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LENGTH,
        salt=salt,
        iterations=ITERATIONS,
    )

    return kdf.derive(password.encode("utf-8"))


def encrypt_file(file_path, password):
    """Encrypt a file using PBKDF2 and AES-256-GCM."""

    source_path = Path(file_path)

    if not source_path.is_file():
        raise FileNotFoundError("The selected file does not exist.")

    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    # Read the original file in binary mode
    with source_path.open("rb") as file:
        file_data = file.read()

    # Generate a fresh random salt and nonce
    salt = os.urandom(SALT_LENGTH)
    nonce = os.urandom(NONCE_LENGTH)

    # Derive the encryption key
    key = derive_key(password, salt)

    # Encrypt using AES-256-GCM
    aesgcm = AESGCM(key)
    encrypted_data = aesgcm.encrypt(nonce, file_data, None)

    # Combine salt, nonce, and encrypted data
    encrypted_content = salt + nonce + encrypted_data

    # Prepare output filename
    ENCRYPTED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = ENCRYPTED_DIR / (source_path.name + ".enc")

    if output_path.exists():
        raise FileExistsError(
            f"An encrypted file already exists: {output_path.name}"
        )

    # Save encrypted data
    try:
        with output_path.open("xb") as encrypted_file:
            encrypted_file.write(encrypted_content)
    except Exception:
        if output_path.exists():
            output_path.unlink()
        raise

    return output_path