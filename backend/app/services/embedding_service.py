"""Embedding service using sentence-transformers (free, local embeddings)."""
import os
from typing import List

class EmbeddingService:
    """Service for creating text embeddings using sentence-transformers."""
    
    def __init__(self):
        self._model = None
        self.model_name = "all-MiniLM-L6-v2"  # Fast, lightweight, 384 dimensions
        self.dimensions = 384
    
    @property
    def model(self):
        """Lazy load the model to avoid startup delay."""
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return self._model
    
    async def create_embedding(self, text: str) -> List[float]:
        """Create embedding for a single text."""
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    # Alias for compatibility
    async def get_embedding(self, text: str) -> List[float]:
        """Alias for create_embedding."""
        return await self.create_embedding(text)
    
    def create_embedding_sync(self, text: str) -> List[float]:
        """Synchronous version for non-async contexts."""
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    async def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for multiple texts."""
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return [emb.tolist() for emb in embeddings]

# Singleton instance
embedding_service = EmbeddingService()
