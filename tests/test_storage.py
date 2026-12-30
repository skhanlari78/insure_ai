import json
import pytest

from src.ingestion.storage import (
    validate_chunks,
    validate_json_extension,
    save_chunks,
    load_chunks
)


@pytest.fixture
def sample_chunks():
    return [
        {
            "chunk_id": "insurance.pdf_p1_c1",
            "filename": "insurance.pdf",
            "page": 1,
            "chunk_index": 1,
            "text": "Franchigia di €250,00."
        }
    ]


def test_validate_valid_chunks(sample_chunks):
    validate_chunks(sample_chunks)


def test_validate_empty_list():
    validate_chunks([])


def test_invalid_chunk_list():
    with pytest.raises(ValueError):
        validate_chunks("Invalid data")


def test_invalid_chunk_dictionary():
    with pytest.raises(ValueError):
        validate_chunks(["Invalid chunk"])


@pytest.mark.parametrize(
    "field",
    [
        "chunk_id",
        "filename",
        "page",
        "chunk_index",
        "text"
    ]
)
def test_missing_required_field(sample_chunks, field):

    del sample_chunks[0][field]

    with pytest.raises(ValueError):
        validate_chunks(sample_chunks)


@pytest.mark.parametrize(
    "field, value",
    [
        ("chunk_id", ""),
        ("filename", ""),
        ("text", ""),
        ("text", "   "),
        ("text", 123),
        ("page", 0),
        ("page", -1),
        ("page", "1"),
        ("page", True),
        ("chunk_index", 0),
        ("chunk_index", 1.5)
    ]
)
def test_invalid_field_value(sample_chunks, field, value):

    sample_chunks[0][field] = value

    with pytest.raises(ValueError):
        validate_chunks(sample_chunks)


def test_valid_json_extension(tmp_path):
    file_path = tmp_path / "chunks.json"

    validate_json_extension(file_path)


def test_uppercase_json_extension(tmp_path):
    file_path = tmp_path / "chunks.JSON"

    validate_json_extension(file_path)


def test_invalid_json_extension(tmp_path):
    file_path = tmp_path / "chunks.txt"

    with pytest.raises(ValueError):
        validate_json_extension(file_path)


def test_save_chunks(tmp_path, sample_chunks):
    file_path = tmp_path / "chunks.json"

    save_chunks(sample_chunks, file_path)

    assert file_path.exists()
    assert file_path.is_file()

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert data == sample_chunks


def test_save_creates_parent_directory(tmp_path, sample_chunks):
    file_path = tmp_path / "processed" / "chunks.json"

    save_chunks(sample_chunks, file_path)

    assert file_path.parent.exists()
    assert file_path.exists()


def test_save_invalid_extension(tmp_path, sample_chunks):
    file_path = tmp_path / "chunks.txt"

    with pytest.raises(ValueError):
        save_chunks(sample_chunks, file_path)


def test_save_directory_path(tmp_path, sample_chunks):

    with pytest.raises(IsADirectoryError):
        save_chunks(sample_chunks, tmp_path)


def test_save_invalid_chunks(tmp_path):
    file_path = tmp_path / "chunks.json"

    with pytest.raises(ValueError):
        save_chunks([{"text": "Invalid chunk"}], file_path)

    assert not file_path.exists()


def test_load_chunks(tmp_path, sample_chunks):
    file_path = tmp_path / "chunks.json"

    file_path.write_text(
        json.dumps(sample_chunks, ensure_ascii=False),
        encoding="utf-8"
    )

    result = load_chunks(file_path)

    assert result == sample_chunks


def test_round_trip(tmp_path, sample_chunks):
    file_path = tmp_path / "chunks.json"

    save_chunks(sample_chunks, file_path)

    loaded_chunks = load_chunks(file_path)

    assert loaded_chunks == sample_chunks


def test_empty_list_round_trip(tmp_path):
    file_path = tmp_path / "chunks.json"

    save_chunks([], file_path)

    assert load_chunks(file_path) == []


def test_load_missing_file(tmp_path):
    file_path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        load_chunks(file_path)


def test_load_directory_path(tmp_path):

    with pytest.raises(IsADirectoryError):
        load_chunks(tmp_path)


def test_load_invalid_extension(tmp_path):
    file_path = tmp_path / "chunks.txt"

    file_path.write_text("[]", encoding="utf-8")

    with pytest.raises(ValueError):
        load_chunks(file_path)


def test_load_corrupted_json(tmp_path):
    file_path = tmp_path / "corrupted.json"

    file_path.write_text(
        '{"page": 1 "text": "Missing comma"}',
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid JSON file"):
        load_chunks(file_path)


def test_load_invalid_data_structure(tmp_path):
    file_path = tmp_path / "invalid.json"

    file_path.write_text(
        '{"name": "InsureAI"}',
        encoding="utf-8"
    )

    with pytest.raises(ValueError):
        load_chunks(file_path)


def test_load_missing_metadata(tmp_path):
    file_path = tmp_path / "invalid.json"

    file_path.write_text(
        '[{"text": "Insurance document"}]',
        encoding="utf-8"
    )

    with pytest.raises(ValueError):
        load_chunks(file_path)


def test_preserve_unicode(tmp_path, sample_chunks):
    file_path = tmp_path / "chunks.json"

    save_chunks(sample_chunks, file_path)

    content = file_path.read_text(encoding="utf-8")

    assert "€250,00" in content

    loaded_chunks = load_chunks(file_path)

    assert loaded_chunks[0]["text"] == "Franchigia di €250,00."