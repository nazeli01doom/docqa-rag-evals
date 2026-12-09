from docqa.chunking import chunk_text


def test_paragraphs_are_packed_under_limit():
    text = "one two three\n\nfour five six\n\nseven eight nine"
    chunks = chunk_text(text, max_words=6, overlap=1)
    assert chunks == ["one two three four five six", "seven eight nine"]


def test_long_paragraph_is_windowed_with_overlap():
    words = [f"w{i}" for i in range(25)]
    chunks = chunk_text(" ".join(words), max_words=10, overlap=2)
    assert all(len(c.split()) <= 10 for c in chunks)
    assert chunks[0].split()[-2:] == chunks[1].split()[:2]  # shared overlap
    assert " ".join(chunks).count("w24") >= 1  # nothing lost at the end
