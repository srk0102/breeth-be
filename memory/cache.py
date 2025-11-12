"""
SQLite Cache Manager
Fast caching for exact request matches
"""

import sqlite3
import json
import hashlib
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

class CacheManager:
    """
    SQLite-based cache for fast lookup of exact matches
    """
    
    def __init__(self, db_path: str = "./data/cache.db"):
        """Initialize cache database"""
        self.db_path = db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Command cache table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS command_cache (
                id TEXT PRIMARY KEY,
                user_request TEXT NOT NULL,
                context_hash TEXT NOT NULL,
                commands TEXT NOT NULL,
                result TEXT,
                success INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                usage_count INTEGER DEFAULT 1
            )
        """)
        
        # Error tracking table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS error_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_request TEXT NOT NULL,
                command TEXT NOT NULL,
                error_message TEXT NOT NULL,
                context TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                resolved INTEGER DEFAULT 0
            )
        """)
        
        # User feedback table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                user_request TEXT NOT NULL,
                response TEXT NOT NULL,
                commands TEXT NOT NULL,
                rating INTEGER,
                feedback TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Performance metrics
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_type TEXT NOT NULL,
                execution_time REAL,
                steps_count INTEGER,
                cache_hit INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def _generate_cache_key(self, user_request: str, context: Dict[str, Any]) -> str:
        """Generate unique cache key"""
        context_str = json.dumps(context, sort_keys=True)
        combined = f"{user_request}:{context_str}"
        return hashlib.md5(combined.encode()).hexdigest()
    
    def get(self, user_request: str, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get cached result if exists"""
        cache_key = self._generate_cache_key(user_request, context)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT commands, result, usage_count
            FROM command_cache
            WHERE id = ? AND success = 1
            ORDER BY timestamp DESC
            LIMIT 1
        """, (cache_key,))
        
        result = cursor.fetchone()
        
        if result:
            # Update usage count
            cursor.execute("""
                UPDATE command_cache
                SET usage_count = usage_count + 1
                WHERE id = ?
            """, (cache_key,))
            conn.commit()
            
            conn.close()
            
            return {
                "commands": json.loads(result[0]),
                "result": result[1],
                "usage_count": result[2] + 1,
                "cached": True
            }
        
        conn.close()
        return None
    
    def set(
        self,
        user_request: str,
        context: Dict[str, Any],
        commands: List[str],
        result: str,
        success: bool = True
    ):
        """Store result in cache"""
        cache_key = self._generate_cache_key(user_request, context)
        context_hash = hashlib.md5(json.dumps(context).encode()).hexdigest()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO command_cache
            (id, user_request, context_hash, commands, result, success, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            cache_key,
            user_request,
            context_hash,
            json.dumps(commands),
            result,
            1 if success else 0,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def store_error(
        self,
        user_request: str,
        command: str,
        error_message: str,
        context: Dict[str, Any]
    ):
        """Store error for tracking"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO error_tracking
            (user_request, command, error_message, context, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_request,
            command,
            error_message,
            json.dumps(context),
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def store_feedback(
        self,
        conversation_id: str,
        user_request: str,
        response: str,
        commands: List[str],
        rating: Optional[int] = None,
        feedback: Optional[str] = None
    ):
        """Store user feedback"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO user_feedback
            (conversation_id, user_request, response, commands, rating, feedback, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            conversation_id,
            user_request,
            response,
            json.dumps(commands),
            rating,
            feedback,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def log_performance(
        self,
        request_type: str,
        execution_time: float,
        steps_count: int,
        cache_hit: bool
    ):
        """Log performance metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO performance_metrics
            (request_type, execution_time, steps_count, cache_hit, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            request_type,
            execution_time,
            steps_count,
            1 if cache_hit else 0,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Cache stats
        cursor.execute("SELECT COUNT(*), SUM(usage_count) FROM command_cache WHERE success = 1")
        cache_stats = cursor.fetchone()
        
        # Error stats
        cursor.execute("SELECT COUNT(*) FROM error_tracking WHERE resolved = 0")
        error_count = cursor.fetchone()[0]
        
        # Feedback stats
        cursor.execute("SELECT AVG(rating), COUNT(*) FROM user_feedback WHERE rating IS NOT NULL")
        feedback_stats = cursor.fetchone()
        
        # Performance stats
        cursor.execute("""
            SELECT 
                AVG(execution_time),
                SUM(CASE WHEN cache_hit = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as cache_hit_rate
            FROM performance_metrics
            WHERE timestamp > datetime('now', '-7 days')
        """)
        perf_stats = cursor.fetchone()
        
        conn.close()
        
        return {
            "cached_commands": cache_stats[0] or 0,
            "total_cache_hits": cache_stats[1] or 0,
            "unresolved_errors": error_count,
            "average_rating": round(feedback_stats[0], 2) if feedback_stats[0] else None,
            "feedback_count": feedback_stats[1],
            "avg_execution_time": round(perf_stats[0], 3) if perf_stats[0] else None,
            "cache_hit_rate": round(perf_stats[1], 1) if perf_stats[1] else 0
        }
    
    def clear_old_entries(self, days: int = 30) -> int:
        """Clear entries older than specified days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM command_cache
            WHERE timestamp < datetime('now', '-' || ? || ' days')
        """, (days,))
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        return deleted

