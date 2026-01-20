import chromadb
from chromadb.utils import embedding_functions

class RAGService:
    def __init__(self):
        # ChromaDB Vector Database
        self.client = chromadb.PersistentClient(path="./vector_db")
        
        # Collection pour CVs
        self.cv_collection = self.client.get_or_create_collection(
            name="cv_embeddings",
            embedding_function=embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
        )
        
        # Collection pour Jobs
        self.job_collection = self.client.get_or_create_collection(
            name="job_embeddings",
            embedding_function=embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
        )
    
    def add_cv_to_rag(self, cv_id, cv_text):
        chunks = self.chunk_text(cv_text)
        
        # Ajoute à ChromaDB
        self.cv_collection.add(
            documents=chunks,
            ids=[f"cv_{cv_id}_chunk_{i}" for i in range(len(chunks))],
            metadatas=[{"cv_id": cv_id, "chunk_index": i} for i in range(len(chunks))]
        )
        return True
    
    def find_relevant_cv_chunks(self, job_description, cv_id, top_k=3):
        # Query ChromaDB
        results = self.cv_collection.query(
            query_texts=[job_description],
            n_results=top_k,
            where={"cv_id": cv_id}
        )
        
        return results['documents'][0] if results['documents'] else []