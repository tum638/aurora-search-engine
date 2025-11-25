import httpx
import string
from typing import List, Dict, Set
from uuid import UUID
from app.models.schemas import Message
from app.core.config import settings
import asyncio

class SearchService:
    def __init__(self):
        self.documents: Dict[UUID, Message] = {}
        self.index: Dict[str, Set[UUID]] = {}
        self.is_ready = False

    async def load_data(self):
        """Fetches data from the source and builds the index."""
        print("Loading data from source...")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            try:
                response = await client.get(settings.API_URL)
                response.raise_for_status()
                data = response.json()
                
                # Handle the specific response structure
                items = data.get("items", [])
                
                for item in items:
                    msg = Message(**item)
                    self.documents[msg.id] = msg
                    self._index_document(msg)
                
                self.is_ready = True
                print(f"Indexed {len(self.documents)} documents.")
            except Exception as e:
                print(f"Error loading data: {e}")
                # In a real app, we might want to retry or fail hard
                pass

    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenizer: lowercase and remove punctuation."""
        text = text.lower()
        # Replace punctuation with spaces to handle cases like "hello,world"
        translator = str.maketrans(string.punctuation, ' ' * len(string.punctuation))
        text = text.translate(translator)
        return text.split()

    def _index_document(self, message: Message):
        """Adds a document to the inverted index."""
        # Indexing message content and user_name
        tokens = self._tokenize(message.message) + self._tokenize(message.user_name)
        
        for token in tokens:
            if token not in self.index:
                self.index[token] = set()
            self.index[token].add(message.id)

    def search(self, query: str, page: int = 1, size: int = 10) -> dict:
        """
        Searches for the query string.
        Returns a dict with results and pagination info.
        """
        if not query:
            return {"total": 0, "results": []}

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return {"total": 0, "results": []}

        # Start with the set of docs matching the first token
        first_token = query_tokens[0]
        result_ids = self.index.get(first_token, set()).copy()

        # Intersect with results for subsequent tokens (AND logic)
        for token in query_tokens[1:]:
            token_ids = self.index.get(token, set())
            result_ids.intersection_update(token_ids)

        # Convert IDs to Message objects
        results = [self.documents[uid] for uid in result_ids]
        
        # Sort results (optional, maybe by timestamp desc)
        results.sort(key=lambda x: x.timestamp, reverse=True)

        # Pagination
        total = len(results)
        start = (page - 1) * size
        end = start + size
        paginated_results = results[start:end]

        return {
            "total": total,
            "page": page,
            "size": size,
            "results": paginated_results
        }

# Global instance
search_service = SearchService()
