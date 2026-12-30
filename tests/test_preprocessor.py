from src.ingestion.preprocessor import clean_text, preprocess_pages


def test_normalize_line_endings():
    text = "First line\r\nSecond line\rThird line"

    result = clean_text(text)

    assert result == "First line\nSecond line\nThird line"


def test_repeated_spaces_and_tabs():
    text = "Insurance    policy\t\tcoverage"

    result = clean_text(text)

    assert result == "Insurance policy coverage"


def test_remove_blank_lines():
    text = "First line\n\n\nSecond line"

    result = clean_text(text)

    assert result == "First line\nSecond line"


def test_strip_whitespace():
    text = "   First line   \n   Second line   "

    result = clean_text(text)

    assert result == "First line\nSecond line"


def test_empty_text():
    assert clean_text("") == ""


def test_whitespace_only():
    assert clean_text("  \n\t  ") == ""


def test_preserve_italian_characters():
    text = "Franchigia: €250,00. La società non è responsabile."

    result = clean_text(text)

    assert result == text


def test_preprocess_pages():
    pages = [
        {
            "filename": "insurance.pdf",
            "page": 1,
            "text": "  Insurance   policy  "
        },
        {
            "filename": "insurance.pdf",
            "page": 2,
            "text": "   \n\t "
        },
        {
            "filename": "insurance.pdf",
            "page": 3,
            "text": "Vehicle coverage"
        }
    ]

    result = preprocess_pages(pages)

    assert len(result) == 2

    assert result[0]["text"] == "Insurance policy"
    assert result[0]["filename"] == "insurance.pdf"
    assert result[0]["page"] == 1

    assert result[1]["page"] == 3
    assert result[1]["text"] == "Vehicle coverage"


def test_preprocess_empty_list():
    assert preprocess_pages([]) == []


def test_original_pages_not_modified():
    pages = [
        {
            "filename": "insurance.pdf",
            "page": 1,
            "text": "  Insurance   policy  "
        }
    ]

    result = preprocess_pages(pages)

    assert pages[0]["text"] == "  Insurance   policy  "
    assert result[0]["text"] == "Insurance policy"
    assert result[0] is not pages[0]