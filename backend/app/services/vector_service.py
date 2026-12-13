from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from app.config.settings import settings
from typing import List, Dict

class VectorService:
    def __init__(self):
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT
        )
        self.collection_name = settings.QDRANT_COLLECTION
    
    async def search_similar_questions(
        self,
        query_embedding: List[float],
        client: str,
        role: str,
        skills: List[str],
        difficulty: str = None,
        category: str = None,
        limit: int = 5
    ) -> List[Dict]:
        """
        Search for similar questions in Qdrant vector DB
        
        Uses semantic search with metadata filtering for:
        - Client/Company name
        - Role/Position  
        - Skills required
        - Difficulty level
        - Question category
        """
        try:
            # Build metadata filters
            filter_conditions = []
            
            # Filter by client (if available in metadata)
            if client:
                filter_conditions.append(
                    FieldCondition(key="client", match=MatchValue(value=client.lower()))
                )
            
            # Filter by role
            if role:
                filter_conditions.append(
                    FieldCondition(key="role", match=MatchValue(value=role.lower()))
                )
            
            # Filter by difficulty
            if difficulty:
                filter_conditions.append(
                    FieldCondition(key="difficulty", match=MatchValue(value=difficulty.lower()))
                )
            
            # Filter by category
            if category:
                filter_conditions.append(
                    FieldCondition(key="category", match=MatchValue(value=category.lower()))
                )
            
            # TODO: Add skill-based filtering when multiple skills are in metadata
            
            # Perform vector search
            search_filter = Filter(must=filter_conditions) if filter_conditions else None
            
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=search_filter,
                limit=limit,
                with_payload=True
            )
            
            # Format results
            similar_questions = []
            for result in results:
                similar_questions.append({
                    "question": result.payload.get("question", result.payload.get("text", "")),
                    "text": result.payload.get("question", result.payload.get("text", "")),
                    "score": result.score,
                    "metadata": {
                        "client": result.payload.get("client"),
                        "role": result.payload.get("role"),
                        "skill": result.payload.get("skill"),
                        "difficulty": result.payload.get("difficulty"),
                        "category": result.payload.get("category"),
                    }
                })
            
            return similar_questions
            
        except Exception as e:
            print(f"Error searching Qdrant: {e}")
            # Return empty list if search fails (graceful degradation)
            return []
    
    async def add_question(
        self,
        question: str,
        embedding: List[float],
        metadata: Dict
    ):
        """Add a new question to vector DB"""
        try:
            point = PointStruct(
                id=metadata.get("id", hash(question)),
                vector=embedding,
                payload={
                    "question": question,
                    "text": question,
                    **metadata
                }
            )
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=[point]
            )
        except Exception as e:
            print(f"Error adding question to Qdrant: {e}")
            raise

vector_service = VectorService()