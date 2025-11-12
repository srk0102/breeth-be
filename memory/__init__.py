"""
Memory and caching system
"""

from .vector_store import VectorStore
from .cache import CacheManager

# Global instances
vector_store = VectorStore()
cache = CacheManager()

__all__ = ['vector_store', 'cache', 'VectorStore', 'CacheManager']

