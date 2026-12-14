
from pathlib import Path
import os
import tempfile

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from encryption.encrypt import (
    SALT_LENGTH,
    NONCE_LENGTH,
    derive_key,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DECRYPTED_DIR = PROJECT_ROOT / "uploads" / "decrypted_files"


def decrypt_file(encrypted_file_path, password):
    """Decrypt an AES-256-GCM encrypted file."""

    encrypted_path = Path(encrypted_file_path)

    if not encrypted_path.is_file():
        raise FileNotFoundError("The encrypted file does not exist.")

    if encrypted_path.suffix != ".enc":
        raise ValueError("The selected file must have a .enc extension.")

    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    # Read encrypted content in binary mode
    encrypted_content = encrypted_path.read_bytes()

    # Check minimum size: salt + nonce + 16-byte GCM tag
    minimum_size = SALT_LENGTH + NONCE_LENGTH + 16

    if len(encrypted_content) < minimum_size:
        raise ValueError("The encrypted file is invalid or incomplete.")

    # Extract salt, nonce, and ciphertext
    salt = encrypted_content[:SALT_LENGTH]

    nonce_start = SALT_LENGTH
    nonce_end = nonce_start + NONCE_LENGTH
    nonce = encrypted_content[nonce_start:nonce_end]

    ciphertext = encrypted_content[nonce_end:]

    # Derive the original encryption key
    key = derive_key(password, salt)

    # Authenticate and decrypt
    aesgcm = AESGCM(key)

    try:
        decrypted_data = aesgcm.decrypt(nonce, ciphertext, None)
    except InvalidTag:
        raise ValueError(
            "Decryption failed: incorrect password or modified file."
        ) from None

    # Prepare output filename
    original_filename = encrypted_path.name[:-4]
    DECRYPTED_DIR.mkdir(parents=True, exist_ok=True)

    output_path = DECRYPTED_DIR / original_filename

    if output_path.exists():
        raise FileExistsError(
            f"A decrypted file already exists: {output_path.name}"
        )

    # Write to a temporary file, then atomically move it into place
    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=DECRYPTED_DIR,
            prefix=".decrypt_",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(decrypted_data)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        if output_path.exists():
            raise FileExistsError(
                f"A decrypted file already exists: {output_path.name}"
            )

        os.link(temporary_path, output_path)

    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()

    return output_path
