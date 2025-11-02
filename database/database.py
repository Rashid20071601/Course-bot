import sqlite3
import aiosqlite
from typing import Optional, Dict, Any, List
from datetime import datetime
import asyncio

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    async def init_db(self):
        """Initialize database with required tables"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS email_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'sent',
                    course_name TEXT,
                    user_id INTEGER
                )
            """)
            
            await db.execute("""
                CREATE TABLE IF NOT EXISTS gift_redemptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    gift_code TEXT NOT NULL,
                    redeemed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_name TEXT
                )
            """)
            
            await db.commit()
    
    async def log_email_sent(self, email: str, full_name: str, phone: str, 
                           course_name: str, user_id: int, status: str = 'sent') -> int:
        """Log sent email to database"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "INSERT INTO email_logs (email, full_name, phone, course_name, user_id, status) VALUES (?, ?, ?, ?, ?, ?)",
                (email, full_name, phone, course_name, user_id, status)
            )
            await db.commit()
            return cursor.lastrowid
    
    async def get_email_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent email logs"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM email_logs ORDER BY sent_at DESC LIMIT ?",
                (limit,)
            )
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def search_by_email(self, email: str) -> List[Dict[str, Any]]:
        """Search logs by email"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM email_logs WHERE email LIKE ? ORDER BY sent_at DESC",
                (f'%{email}%',)
            )
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def log_gift_redeemed(self, user_id: int, gift_code: str, user_name: str = "") -> int:
        """Log gift code redemption"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "INSERT INTO gift_redemptions (user_id, gift_code, user_name) VALUES (?, ?, ?)",
                (user_id, gift_code, user_name)
            )
            await db.commit()
            return cursor.lastrowid
    
    async def check_gift_redeemed(self, user_id: int, gift_code: str) -> bool:
        """Check if user already redeemed this gift code"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT id FROM gift_redemptions WHERE user_id = ? AND gift_code = ?",
                (user_id, gift_code)
            )
            result = await cursor.fetchone()
            return result is not None