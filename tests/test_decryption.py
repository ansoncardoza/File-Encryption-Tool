
import pytest

from encryption.encrypt import encrypt_file
from encryption.decrypt import decrypt_file


def test_decrypt_file_success(tmp_path, monkeypatch):
    # Arrange: Create an original file
    original_file = tmp_path / "confidential.txt"
    original_content = b"Confidential information for decryption testing."
    original_file.write_bytes(original_content)

    # Use temporary directories for encryption and decryption
    encrypted_output_dir = tmp_path / "encrypted_files"
    decrypted_output_dir = tmp_path / "decrypted_files"

    monkeypatch.setattr(
        "encryption.encrypt.ENCRYPTED_DIR",
        encrypted_output_dir
    )
    monkeypatch.setattr(
        "encryption.decrypt.DECRYPTED_DIR",
        decrypted_output_dir
    )

    # Encrypt the original file
    encrypted_path = encrypt_file(
        original_file,
        "TestPassword@123"
    )

    # Act: Decrypt the encrypted file
    decrypted_path = decrypt_file(
        encrypted_path,
        "TestPassword@123"
    )

    # Assert: Verify recovered content
    assert decrypted_path.exists()
    assert decrypted_path.read_bytes() == original_content


def test_decrypt_file_wrong_password(tmp_path, monkeypatch):
    original_file = tmp_path / "secret.txt"
    original_file.write_bytes(b"Secret information.")

    # Use temporary directories for encryption and decryption
    encrypted_output_dir = tmp_path / "encrypted_files"
    decrypted_output_dir = tmp_path / "decrypted_files"

    monkeypatch.setattr(
        "encryption.encrypt.ENCRYPTED_DIR",
        encrypted_output_dir
    )
    monkeypatch.setattr(
        "encryption.decrypt.DECRYPTED_DIR",
        decrypted_output_dir
    )

    encrypted_path = encrypt_file(
        original_file,
        "CorrectPassword@123"
    )

    with pytest.raises(ValueError, match="incorrect password or modified file"):
        decrypt_file(encrypted_path, "WrongPassword@123")

    # No decrypted output should be created
    assert not decrypted_output_dir.exists()


def test_decrypt_file_modified_content(tmp_path, monkeypatch):
    original_file = tmp_path / "evidence.txt"
    original_file.write_bytes(b"Original evidence content.")

    # Use temporary directories for encryption and decryption
    encrypted_output_dir = tmp_path / "encrypted_files"
    decrypted_output_dir = tmp_path / "decrypted_files"

    monkeypatch.setattr(
        "encryption.encrypt.ENCRYPTED_DIR",
        encrypted_output_dir
    )
    monkeypatch.setattr(
        "encryption.decrypt.DECRYPTED_DIR",
        decrypted_output_dir
    )

    encrypted_path = encrypt_file(
        original_file,
        "TestPassword@123"
    )

    # Modify the encrypted data
    encrypted_data = bytearray(encrypted_path.read_bytes())
    encrypted_data[-1] ^= 1
    encrypted_path.write_bytes(encrypted_data)

    with pytest.raises(ValueError, match="incorrect password or modified file"):
        decrypt_file(encrypted_path, "TestPassword@123")

    assert not decrypted_output_dir.exists()


def test_decrypt_file_missing_input():
    with pytest.raises(FileNotFoundError):
        decrypt_file("missing_file.enc", "TestPassword@123")


def test_decrypt_file_invalid_extension(tmp_path):
    invalid_file = tmp_path / "document.txt"
    invalid_file.write_bytes(b"Some content")

    with pytest.raises(ValueError, match="must have a .enc extension"):
        decrypt_file(invalid_file, "TestPassword@123")
