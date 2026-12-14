
from pathlib import Path

import pytest

from encryption.encrypt import encrypt_file


def test_encrypt_file_success(tmp_path, monkeypatch):
    # Arrange: Create a temporary input file
    original_file = tmp_path / "sample.txt"
    original_file.write_text(
        "Confidential information for encryption testing.",
        encoding="utf-8"
    )

    # Use a temporary output directory for this test
    test_output_dir = tmp_path / "encrypted"
    monkeypatch.setattr(
        "encryption.encrypt.ENCRYPTED_DIR",
        test_output_dir
    )

    # Act: Encrypt the file
    encrypted_path = encrypt_file(
        original_file,
        "TestPassword@123"
    )

    # Assert: Verify the encrypted file exists
    assert encrypted_path.exists()
    assert encrypted_path.suffix == ".enc"

    # Verify the encrypted file contains binary data
    encrypted_data = encrypted_path.read_bytes()
    assert len(encrypted_data) > 16 + 12 + 16


def test_encrypt_file_wrong_input():
    with pytest.raises(FileNotFoundError):
        encrypt_file("nonexistent_file.txt", "TestPassword@123")


def test_encrypt_file_empty_password(tmp_path):
    original_file = tmp_path / "sample.txt"
    original_file.write_text("Test content", encoding="utf-8")

    with pytest.raises(ValueError):
        encrypt_file(original_file, "")