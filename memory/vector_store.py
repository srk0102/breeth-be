"""
Vector Store using Pinecone
Semantic memory for successful patterns and error prevention
"""

from pinecone import Pinecone, ServerlessSpec
from typing import List, Dict, Any, Optional
import os
import json
import hashlib
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class VectorStore:
    """
    Pinecone-based vector store for semantic memory
    """
    
    def __init__(self):
        """Initialize Pinecone connection"""
        self.api_key = os.getenv("PINECONE")
        if not self.api_key:
            print("⚠️  PINECONE API key not found. Vector store disabled.")
            self.enabled = False
            return
        
        try:
            self.pc = Pinecone(api_key=self.api_key)
            self.index_name = "breeth-ai"
            self.dimension = 1536  # OpenAI embedding dimension
            
            # Create index if it doesn't exist
            self._ensure_index()
            
            # Get index
            self.index = self.pc.Index(self.index_name)
            self.enabled = True
            print("✅ Pinecone vector store initialized")
            
        except Exception as e:
            print(f"⚠️  Pinecone initialization failed: {e}")
            self.enabled = False
    
    def _ensure_index(self):
        """Create index if it doesn't exist"""
        try:
            existing_indexes = [idx.name for idx in self.pc.list_indexes()]
            
            if self.index_name not in existing_indexes:
                self.pc.create_index(
                    name=self.index_name,
                    dimension=self.dimension,
                    metric='cosine',
                    spec=ServerlessSpec(
                        cloud='aws',
                        region='us-east-1'
                    )
                )
                print(f"✅ Created Pinecone index: {self.index_name}")
        except Exception as e:
            print(f"⚠️  Index creation error: {e}")
    
    def _generate_id(self, text: str, prefix: str = "cmd") -> str:
        """Generate unique ID"""
        hash_str = hashlib.md5(f"{text}{datetime.now().isoformat()}".encode()).hexdigest()
        return f"{prefix}_{hash_str[:16]}"
    
    def _get_embedding(self, text: str) -> List[float]:
        """
        Get embedding from OpenAI
        Uses text-embedding-3-small model
        """
        try:
            from openai import OpenAI
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            
            response = client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            
            return response.data[0].embedding
        except Exception as e:
            print(f"⚠️  Embedding error: {e}")
            return None
    
    def store_success(
        self,
        user_request: str,
        commands: List[str],
        result: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """Store successful command pattern"""
        if not self.enabled:
            return
        
        try:
            embedding = self._get_embedding(user_request)
            if not embedding:
                return
            
            vector_id = self._generate_id(user_request, "success")
            
            metadata = {
                "type": "success",
                "request": user_request,
                "commands": json.dumps(commands),
                "result": result,
                "timestamp": datetime.now().isoformat(),
                "context_keys": list(context.keys()) if context else []
            }
            
            self.index.upsert(
                vectors=[(vector_id, embedding, metadata)],
                namespace="success_patterns"
            )
            
        except Exception as e:
            print(f"⚠️  Error storing success: {e}")
    
    def store_error(
        self,
        user_request: str,
        command: str,
        error_message: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """Store error pattern to avoid repeating"""
        if not self.enabled:
            return
        
        try:
            # Prefix with ERROR for easier identification
            error_text = f"ERROR: {user_request}"
            embedding = self._get_embedding(error_text)
            if not embedding:
                return
            
            vector_id = self._generate_id(user_request, "error")
            
            metadata = {
                "type": "error",
                "request": user_request,
                "command": command,
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }
            
            self.index.upsert(
                vectors=[(vector_id, embedding, metadata)],
                namespace="error_patterns"
            )
            
        except Exception as e:
            print(f"⚠️  Error storing error pattern: {e}")
    
    def find_similar_successes(
        self,
        user_request: str,
        top_k: int = 3,
        min_score: float = 0.85
    ) -> List[Dict[str, Any]]:
        """Find similar successful patterns"""
        if not self.enabled:
            return []
        
        try:
            embedding = self._get_embedding(user_request)
            if not embedding:
                return []
            
            results = self.index.query(
                vector=embedding,
                top_k=top_k,
                namespace="success_patterns",
                include_metadata=True
            )
            
            similar = []
            for match in results.matches:
                if match.score >= min_score:
                    similar.append({
                        "request": match.metadata.get("request"),
                        "commands": json.loads(match.metadata.get("commands", "[]")),
                        "result": match.metadata.get("result"),
                        "similarity": match.score,
                        "timestamp": match.metadata.get("timestamp")
                    })
            
            return similar
            
        except Exception as e:
            print(f"⚠️  Error finding similar successes: {e}")
            return []
    
    def check_for_errors(
        self,
        user_request: str,
        top_k: int = 5,
        min_score: float = 0.80
    ) -> List[Dict[str, Any]]:
        """Check if request is similar to past errors"""
        if not self.enabled:
            return []
        
        try:
            error_text = f"ERROR: {user_request}"
            embedding = self._get_embedding(error_text)
            if not embedding:
                return []
            
            results = self.index.query(
                vector=embedding,
                top_k=top_k,
                namespace="error_patterns",
                include_metadata=True
            )
            
            errors = []
            for match in results.matches:
                if match.score >= min_score:
                    errors.append({
                        "request": match.metadata.get("request"),
                        "command": match.metadata.get("command"),
                        "error": match.metadata.get("error"),
                        "similarity": match.score,
                        "timestamp": match.metadata.get("timestamp")
                    })
            
            return errors
            
        except Exception as e:
            print(f"⚠️  Error checking for errors: {e}")
            return []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        if not self.enabled:
            return {"enabled": False}
        
        try:
            stats = self.index.describe_index_stats()
            return {
                "enabled": True,
                "total_vectors": stats.total_vector_count,
                "namespaces": stats.namespaces,
                "dimension": stats.dimension
            }
        except Exception as e:
            return {"enabled": True, "error": str(e)}
    
    def clear_namespace(self, namespace: str):
        """Clear all vectors in a namespace"""
        if not self.enabled:
            return
        
        try:
            self.index.delete(delete_all=True, namespace=namespace)
            print(f"✅ Cleared namespace: {namespace}")
        except Exception as e:
            print(f"⚠️  Error clearing namespace: {e}")

