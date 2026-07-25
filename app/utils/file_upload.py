"""
File Upload Utility
"""

import os
import uuid

from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename


ALLOWED_IMAGE_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "webp"
}


def allowed_file(filename: str) -> bool:
    """
    Check whether the uploaded file has an allowed extension.
    """

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_IMAGE_EXTENSIONS
    )


def generate_unique_filename(filename: str) -> str:
    """
    Generate a unique filename using UUID.
    """

    extension = filename.rsplit(".", 1)[1].lower()

    return f"{uuid.uuid4().hex}.{extension}"


def save_profile_picture(file: FileStorage) -> str:
    """
    Save a profile picture securely.

    Returns the generated filename.
    """

    if not allowed_file(file.filename):
        raise ValueError(
            "Invalid file type."
        )

    filename = secure_filename(file.filename)

    unique_filename = generate_unique_filename(
        filename
    )

    upload_folder = os.path.join(
        current_app.root_path,
        "static",
        "uploads",
        "profiles"
    )

    os.makedirs(
        upload_folder,
        exist_ok=True
    )

    file.save(
        os.path.join(
            upload_folder,
            unique_filename
        )
    )

    return unique_filename


def delete_profile_picture(filename: str) -> None:
    """
    Delete an existing profile picture.

    The default profile image is never deleted.
    """

    if (
        not filename
        or filename == "default.png"
    ):
        return

    filepath = os.path.join(
        current_app.root_path,
        "static",
        "uploads",
        "profiles",
        filename
    )

    if os.path.exists(filepath):
        os.remove(filepath)