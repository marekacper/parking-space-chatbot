import re
from pathlib import Path

import weaviate
from weaviate.classes.config import DataType, Property

from src.config import get_embeddings

DATA_DIR = Path('data')
COLLECTION_NAME = 'ParkingDoc'


def load_chunks(data_dir=DATA_DIR):
    chunks = []
    for path in sorted(data_dir.glob('*.md')):
        text = path.read_text(encoding='utf-8')
        parts = re.split(r'^## ', text, flags=re.MULTILINE)
        for part in parts[1:]:
            header, _, body = part.partition('\n')
            header = header.strip()
            chunks.append(
                {
                    'source': path.name,
                    'section': header,
                    'text': f'{header}\n{body.strip()}',
                }
            )
    return chunks


def create_collection(client):
    if client.collections.exists(COLLECTION_NAME):
        client.collections.delete(COLLECTION_NAME)
    return client.collections.create(
        name=COLLECTION_NAME,
        properties=[
            Property(name='text', data_type=DataType.TEXT),
            Property(name='source', data_type=DataType.TEXT),
            Property(name='section', data_type=DataType.TEXT),
        ],
    )


def ingest():
    chunks = load_chunks()
    vectors = get_embeddings().embed_documents([chunk['text'] for chunk in chunks])

    client = weaviate.connect_to_local()
    try:
        collection = create_collection(client)
        with collection.batch.dynamic() as batch:
            for chunk, vector in zip(chunks, vectors):
                batch.add_object(properties=chunk, vector=vector)
        failed = len(collection.batch.failed_objects)
        total = collection.aggregate.over_all(total_count=True).total_count
        print(f'Stored {total} chunks, failed {failed}')
    finally:
        client.close()


if __name__ == '__main__':
    ingest()
