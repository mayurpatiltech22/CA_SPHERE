import os
import tempfile


def save_uploaded_file(uploaded_file, allowed_extensions):

    filename = uploaded_file.filename or ""

    extension = os.path.splitext(filename)[1].lower()

    if extension not in allowed_extensions:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    content = uploaded_file.file.read()

    if not content:
        raise ValueError("Uploaded file is empty.")

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=extension
    ) as temp_file:

        temp_file.write(content)

        return temp_file.name


def delete_temp_files(file_paths):

    for path in file_paths:

        if path and os.path.exists(path):
            os.remove(path)