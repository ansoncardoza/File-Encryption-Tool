from dotenv import load_dotenv
import os

from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_from_directory,
    abort,
)

from werkzeug.utils import secure_filename


from encryption.encrypt import encrypt_file
from encryption.decrypt import decrypt_file


PROJECT_ROOT = Path(__file__).resolve().parent
UPLOAD_DIR = PROJECT_ROOT / "uploads" / "temp"
ENCRYPTED_DIR = PROJECT_ROOT / "uploads" / "encrypted_files"
DECRYPTED_DIR = PROJECT_ROOT / "uploads" / "decrypted_files"

app = Flask(__name__)

# Load environment variables from .env
load_dotenv()

# Configure Flask session security
app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is not configured.")


# Dashboard
@app.route("/")
def index():
    encrypted_files = sorted(
        [f for f in ENCRYPTED_DIR.glob("*") if f.is_file()],
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )

    decrypted_files = sorted(
        [f for f in DECRYPTED_DIR.glob("*") if f.is_file()],
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )

    return render_template(
        "index.html",
        total_encrypted=len(encrypted_files),
        total_decrypted=len(decrypted_files),
        encrypted_files=encrypted_files,
        decrypted_files=decrypted_files,
    )


# Encrypt File
@app.route("/encrypt", methods=["GET", "POST"])
def encrypt():
    if request.method == "POST":
        uploaded_file = request.files.get("file")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not uploaded_file or not uploaded_file.filename:
            flash("Please select a file to encrypt.", "error")
            return redirect(url_for("encrypt"))

        if not password:
            flash("Please enter an encryption password.", "error")
            return redirect(url_for("encrypt"))

        if len(password) < 12:
            flash("Weak password. Use at least 12 characters.", "error")
            return redirect(url_for("encrypt"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("encrypt"))

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        filename = secure_filename(uploaded_file.filename)

        if not filename:
            flash("Invalid filename. Please select another file.", "error")
            return redirect(url_for("encrypt"))
        input_path = UPLOAD_DIR / filename

        if input_path.exists():
            flash("A file with this name is already being processed.", "error")
            return redirect(url_for("encrypt"))

        try:
            uploaded_file.save(input_path)

            encrypted_path = encrypt_file(input_path, password)

            flash(
                f"File encrypted successfully: {encrypted_path.name}",
                "success"
            )

        except (ValueError, FileExistsError, OSError) as error:
            flash(str(error), "error")

        finally:
            if input_path.exists():
                input_path.unlink()

        return redirect(url_for("encrypt"))

    return render_template("encrypt.html")


# Decrypt File
@app.route("/decrypt", methods=["GET", "POST"])
def decrypt():
    if request.method == "POST":
        uploaded_file = request.files.get("file")
        password = request.form.get("password", "")

        if not uploaded_file or not uploaded_file.filename:
            flash("Please select an encrypted file.", "error")
            return redirect(url_for("decrypt"))

        if not password:
            flash("Please enter the original password.", "error")
            return redirect(url_for("decrypt"))

        filename = secure_filename(uploaded_file.filename)

        if not filename:
            flash("Invalid filename. Please select another file.", "error")
            return redirect(url_for("decrypt"))

        if not filename.endswith(".enc"):
            flash("Please upload a file with the .enc extension.", "error")
            return redirect(url_for("decrypt"))

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        input_path = UPLOAD_DIR / filename

        if input_path.exists():
            flash("A file with this name is already being processed.", "error")
            return redirect(url_for("decrypt"))

        try:
            uploaded_file.save(input_path)

            decrypted_path = decrypt_file(input_path, password)

            flash(
                f"File decrypted successfully: {decrypted_path.name}",
                "success"
                )

        except (ValueError, FileNotFoundError, FileExistsError, OSError) as error:
            flash(str(error), "error")

        finally:
            if input_path.exists():
                input_path.unlink()

        return redirect(url_for("decrypt"))

    return render_template("decrypt.html")


# History

# History Overview
@app.route("/history")
def history():
    return render_template("history.html")


# Encrypted Evidence
@app.route("/history/encrypted")
def encrypted_evidence():
    encrypted_files = sorted(
        [f for f in ENCRYPTED_DIR.glob("*") if f.is_file()],
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )

    return render_template(
        "history.html",
        evidence_type="encrypted",
        evidence_title="Encrypted Evidence",
        evidence_folder="uploads/encrypted_files/",
        evidence_files=encrypted_files,
    )


# Decrypted Evidence
@app.route("/history/decrypted")
def decrypted_evidence():
    decrypted_files = sorted(
        [f for f in DECRYPTED_DIR.glob("*") if f.is_file()],
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )

    return render_template(
        "history.html",
        evidence_type="decrypted",
        evidence_title="Decrypted Evidence",
        evidence_folder="uploads/decrypted_files/",
        evidence_files=decrypted_files,
    )


# Download Encrypted or Decrypted Files
@app.route("/download/<file_type>/<path:filename>")
def download_file(file_type, filename):

    directories = {
        "encrypted": ENCRYPTED_DIR,
        "decrypted": DECRYPTED_DIR,
    }

    directory = directories.get(file_type)

    if directory is None:
        abort(404)

    return send_from_directory(
        directory,
        filename,
        as_attachment=True,
    )


if __name__ == "__main__":
    app.run(debug=False)
