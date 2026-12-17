import weaviate

from src.config import get_embeddings

def search_docs(question, limit=3):
    vector = get_embeddings().embed_query(question)
    
    client = weaviate.connect_to_local()

    try:
        collection = client.collections.get('ParkingDoc')
        result = collection.query.near_vector(near_vector=vector, limit=limit) 
        return [obj.properties for obj in result.objects]
    finally:
        client.close()