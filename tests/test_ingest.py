from src.ingest import load_chunks


def test_load_chunks_splits_by_section(tmp_path):
    text = '# Prices\nintro\n## Weekdays\n8 PLN\n## Weekend\n12 PLN\n'
    (tmp_path / 'prices.md').write_text(text, encoding='utf-8')

    chunks = load_chunks(tmp_path)

    assert [chunk['section'] for chunk in chunks] == ['Weekdays', 'Weekend']
    assert chunks[0] == {
        'source': 'prices.md',
        'section': 'Weekdays',
        'text': 'Weekdays\n8 PLN',
    }


def test_load_chunks_ignores_other_files(tmp_path):
    (tmp_path / 'notes.txt').write_text('## Secret\nnot a document\n', encoding='utf-8')
    assert load_chunks(tmp_path) == []
