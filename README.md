# 🔐 File Encryption Tool

A Python-based web application for securely encrypting and decrypting files using **AES-256-GCM** authenticated encryption.

The application allows users to protect files with a password through a simple Flask web interface.

## Project Overview
The File Encryption Tool demonstrates practical implementation of symmetric encryption, password-based key derivation, cryptographic authentication, and secure file handling.

## Screenshots
The application provides a simple web interface for password-based file encryption and decryption using AES-256-GCM.
### Application Dashboard
![File Encryption Tool Dashboard](Screenshots/File%20Enxryption%20Tool.png)

### Successful Encryption
![Successful Encryption](Screenshots/Encryption%20Successful.png)

### Successful Decryption
![Successful Decryption](Screenshots/Decryption%20Successful.png)

### Encrypted File History
![Encrypted File History](Screenshots/Encrypted%20Evidence%20History.png)

### Decrypted File History
![Decrypted File History](Screenshots/Decrypted%20Evidence%20History.png)

### Security Validation
![Incorrect Password or Modified File](Screenshots/Incorrect%20Password%20or%20Modified.png)

Explore the [Screenshots folder](https://github.com/ansoncardoza/File-Encryption-Tool/tree/main/Screenshots) for additional application views, encryption and decryption workflows, file history, and security validation tests.

## Key Features

- AES-256-GCM authenticated file encryption.
- PBKDF2-HMAC-SHA256 password-based key derivation.
- Random salt and unique nonce generation.
- Password confirmation during encryption.
- Secure decryption with authentication verification.
- Detection of incorrect passwords and modified encrypted files.
- Separate encrypted and decrypted file history.
- File download functionality.
- Flask web interface.

## Technology Stack

- Python 3.12
- Flask
- Cryptography
- AES-256-GCM
- PBKDF2-HMAC-SHA256
- HTML, CSS and JavaScript
- Pytest

## Security Configuration

The application uses:
- 256-bit encryption keys.
- 16-byte random salt.
- 12-byte nonce.
- 600,000 PBKDF2 iterations.
- AES-GCM authentication tag.

## Project Structure

```text
File-Encryption-Tool/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── encryption/
│   ├── __init__.py
│   ├── encrypt.py
│   └── decrypt.py
│
├── templates/
│   ├── index.html
│   ├── encrypt.html
│   ├── decrypt.html
│   └── history.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
└── tests/
    ├── test_encryption.py
    └── test_decryption.py
```
## How Encryption Works

The application uses **AES-256-GCM**, a symmetric authenticated encryption algorithm.

### Encryption Workflow

1. The user selects a file and enters a password.
2. The application reads the file in binary mode.
3. A cryptographically secure random 16-byte salt is generated.
4. PBKDF2-HMAC-SHA256 derives a 256-bit encryption key from the password and salt.
5. A unique random 12-byte nonce is generated.
6. AES-256-GCM encrypts the file contents.
7. The authentication tag is generated as part of the encrypted output.
8. The application saves the salt, nonce and encrypted data.

### Decryption Workflow

1. The user uploads the encrypted `.enc` file.
2. The application extracts the salt and nonce.
3. The user enters the original password.
4. PBKDF2 derives the encryption key again.
5. AES-256-GCM verifies the authentication tag and decrypts the data.
6. If authentication succeeds, the original file is recovered.
7. If the password is incorrect or the encrypted data has been modified, decryption fails.

### Encrypted File Format

The application stores encrypted files in this binary format:

```text
[16-byte Salt]
      +
[12-byte Nonce]
      +
[Ciphertext + Authentication Tag]
```
## Security Considerations and Limitations

### Security Measures

- Uses AES-256-GCM authenticated encryption.
- Derives encryption keys using PBKDF2-HMAC-SHA256.
- Generates random salts and nonces using Python's cryptographically secure random generator.
- Rejects incorrect passwords and modified encrypted files.
- Uses environment variables for Flask secret configuration.
- Excludes secrets, virtual environments and local user files from Git tracking.
- Disables Flask debug mode.

### Limitations and Responsible Usage

- If the original password is lost, the encrypted file cannot be recovered through this application.
- Password strength is important for protecting encrypted data.
- The application is a learning and portfolio project, not a certified enterprise encryption product.
- Files are currently processed in memory, so very large files may require substantial RAM.
- Local Flask execution is intended for development and demonstration, not direct public internet exposure.
- Users should maintain secure backups of original files before encryption.
- Encrypted and decrypted files are stored locally; users are responsible for protecting those files.

### Responsible Use

This project is intended for educational purposes, personal file protection and cybersecurity learning. Use it only with files you own or are authorized to handle.

### Cryptographic Configuration

| Parameter | Configuration |
|---        |---            |
| Encryption algorithm | AES-256-GCM |
| Key length           | 256 bits    |
| Key derivation       | PBKDF2-HMAC-SHA256 |
| PBKDF2 iterations    | 600,000 |
| Salt length          | 16 bytes |
| Nonce length         | 12 bytes |
| Authentication       | GCM authentication tag |

### Security Benefits

- Passwords are not stored in encrypted files.
- Random salts make derived keys different even when passwords are reused.
- Unique nonces are generated for encryption operations.
- GCM authentication detects unauthorized modifications.
- Incorrect passwords cannot produce successfully authenticated plaintext.
- Decrypted output is saved only after authentication succeeds.

### Folder and File Description

| Component          | Description            |
|---                 |---                     |
| `app.py`           | Main Flask application |
| `encryption/`      | Core encryption and decryption modules |
| `templates/`       | Application HTML templates |
| `static/`          | CSS styling and JavaScript |
| `tests/`           | Automated encryption and decryption tests |
| `requirements.txt` | Project dependencies |
| `.gitignore`       | Excludes secrets, virtual environments and generated files |

**Note:** Runtime folders such as `uploads/`, `instance/` and `venv/` are intentionally excluded from the repository because they contain local data or environment-specific files.

## Project Status

Core encryption and decryption functionality implemented and tested.

## Installation and Setup

**Windows PowerShell:**

### 1. Clone the Repository

git clone https://github.com/ansoncardoza/File-Encryption-Tool.git

cd File-Encryption-Tool

### 2. Create a Virtual Environment

python -m venv venv

### 3. Activate the Virtual Environment

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1

### 4. Install Dependencies

python -m pip install -r requirements.txt

### 5. Configure Environment Variables

Create a `.env` file in the project root.

Add:
FLASK_SECRET_KEY=your-generated-secret-key

Generate a secure secret locally using:

python -c "import secrets; print(secrets.token_hex(32))"

Never commit your `.env` file or share your secret key.

### 6. Run the Application

python app.py

Open your browser at:

http://127.0.0.1:5000

## Running Automated Tests

Run the test suite using:

python -m pytest -v

The project currently includes 8 automated tests covering encryption, decryption, incorrect passwords, modified encrypted files, missing files and invalid file extensions.
