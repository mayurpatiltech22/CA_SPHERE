from pathlib import Path

from shared.storage import (
    upload_file,
    download_file,
    delete_file,
    create_signed_url
)


def test_storage():

    sample_file = Path("storage_test.txt")

    try:

        # Create a sample file
        sample_file.write_text(
            "CA_SPHERE shared storage test",
            encoding="utf-8"
        )

        print("\n1. Uploading file...")

        upload_result = upload_file(
            sample_file,
            "testing/storage_test.txt"
        )

        print(upload_result)

        print("\n2. Generating signed URL...")

        url_result = create_signed_url(
            "testing/storage_test.txt"
        )

        print("Signed URL generated successfully!")

        print("\n3. Downloading file...")

        download_result = download_file(
            "testing/storage_test.txt",
            "storage_downloads/storage_test.txt"
        )

        print(download_result)

        print("\n4. Deleting uploaded file...")

        delete_result = delete_file(
            "testing/storage_test.txt"
        )

        print(delete_result)

        print("\nSUCCESS: Storage test completed!")

    except Exception as error:

        print("\nSTORAGE TEST FAILED!")
        print("Error:", error)

    finally:

        if sample_file.exists():
            sample_file.unlink()


if __name__ == "__main__":
    test_storage()