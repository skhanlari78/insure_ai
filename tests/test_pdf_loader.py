import pytest
import pymupdf
from src.ingestion.pdf_loader import load_pdf


# Negative tests

def test_missing_file(tmp_path):

    file_path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        load_pdf(file_path)


def test_unsupported_extension(tmp_path):

    file_path = tmp_path / "document.txt"
    file_path.write_text("Example content")

    with pytest.raises(ValueError, match="Unsupported file format"):
        load_pdf(file_path)


def test_directory_path(tmp_path):

    directory = tmp_path / "documents"
    directory.mkdir()

    with pytest.raises(IsADirectoryError):
        load_pdf(directory)


def test_corrupted_pdf(tmp_path):

    file_path = tmp_path / "invalid.pdf"
    file_path.write_text("This is not a valid PDF.")

    with pytest.raises(ValueError, match="Invalid PDF document"):
        load_pdf(file_path)


def test_password_protected_pdf(tmp_path):

    file_path = tmp_path / "protected.pdf"

    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "Protected insurance document.")

        doc.save(
            file_path,
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            owner_pw="owner_password",
            user_pw="user_password"
        )

    with pytest.raises(ValueError, match="Password-protected PDF"):
        load_pdf(file_path)


# Positive tests

def test_valid_pdf(tmp_path):

    # Arrange
    file_path = tmp_path / "valid.pdf"

    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "Hail damage is covered.")
        doc.save(file_path)

    # Act
    pages = load_pdf(file_path)

    # Assert
    assert len(pages) == 1
    assert pages[0]["filename"] == "valid.pdf"
    assert pages[0]["page"] == 1
    assert "Hail damage is covered." in pages[0]["text"]


def test_multipage_pdf(tmp_path):

    # Arrange
    file_path = tmp_path / "multipage.pdf"

    contents = [
        "Hail damage coverage",
        "Theft coverage",
        "Fire damage coverage"
    ]

    with pymupdf.open() as doc:
        for content in contents:
            page = doc.new_page()
            page.insert_text((72, 72), content)

        doc.save(file_path)

    # Act
    pages = load_pdf(file_path)

    # Assert
    assert len(pages) == 3

    for index, content in enumerate(contents):

        assert pages[index]["filename"] == "multipage.pdf"
        assert pages[index]["page"] == index + 1
        assert content in pages[index]["text"]


def test_blank_page(tmp_path):

    # Arrange
    file_path = tmp_path / "blank.pdf"

    with pymupdf.open() as doc:
        doc.new_page()
        doc.save(file_path)

    # Act
    pages = load_pdf(file_path)

    # Assert
    assert len(pages) == 1
    assert pages[0]["page"] == 1
    assert pages[0]["text"].strip() == ""