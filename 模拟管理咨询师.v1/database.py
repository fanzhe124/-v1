import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
from config import Config

class DatabaseManager:
    """数据库管理器"""

    def __init__(self):
        self.db_path = Config.DATABASE_PATH
        self._init_database()

    def _init_database(self):
        """初始化数据库表结构"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # 创建对话会话表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    user_question TEXT NOT NULL,
                    status TEXT DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # 创建对话消息表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER,
                    role TEXT NOT NULL,
                    agent_name TEXT NOT NULL,
                    content TEXT NOT NULL,
                    round_number INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversation_id) REFERENCES conversations (id)
                )
            """)

            # 创建结论表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conclusions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER,
                    content TEXT NOT NULL,
                    confidence_score REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversation_id) REFERENCES conversations (id)
                )
            """)

            # 执行数据库迁移
            self._migrate_database(cursor)

            conn.commit()

    def _migrate_database(self, cursor):
        """数据库迁移 - 添加缺失的列"""
        try:
            # 检查conclusions表是否有updated_at列
            cursor.execute("PRAGMA table_info(conclusions)")
            columns = [column[1] for column in cursor.fetchall()]

            if 'updated_at' not in columns:
                print("数据库迁移: 添加conclusions表的updated_at列")
                # SQLite不支持带默认值的ALTER TABLE，需要分步骤
                cursor.execute("ALTER TABLE conclusions ADD COLUMN updated_at TIMESTAMP")
                # 为现有记录设置默认值
                cursor.execute("UPDATE conclusions SET updated_at = CURRENT_TIMESTAMP WHERE updated_at IS NULL")

        except Exception as e:
            print(f"数据库迁移警告: {e}")
            # 如果迁移失败，尝试重新创建表
            try:
                cursor.execute("DROP TABLE IF EXISTS conclusions_backup")
                cursor.execute("""
                    CREATE TABLE conclusions_backup AS
                    SELECT id, conversation_id, content, confidence_score, created_at, created_at as updated_at
                    FROM conclusions
                """)
                cursor.execute("DROP TABLE conclusions")
                cursor.execute("""
                    CREATE TABLE conclusions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        conversation_id INTEGER,
                        content TEXT NOT NULL,
                        confidence_score REAL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (conversation_id) REFERENCES conversations (id)
                    )
                """)
                cursor.execute("""
                    INSERT INTO conclusions (id, conversation_id, content, confidence_score, created_at, updated_at)
                    SELECT * FROM conclusions_backup
                """)
                cursor.execute("DROP TABLE conclusions_backup")
                print("数据库迁移: 重新创建conclusions表成功")
            except Exception as e2:
                print(f"数据库迁移失败: {e2}")

    def create_conversation(self, title: str, user_question: str) -> int:
        """创建新的对话会话"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO conversations (title, user_question) VALUES (?, ?)",
                (title, user_question)
            )
            conn.commit()
            return cursor.lastrowid

    def add_message(self, conversation_id: int, role: str, agent_name: str,
                   content: str, round_number: int = 1):
        """添加对话消息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO messages
                   (conversation_id, role, agent_name, content, round_number)
                   VALUES (?, ?, ?, ?, ?)""",
                (conversation_id, role, agent_name, content, round_number)
            )
            conn.commit()

    def get_conversation_messages(self, conversation_id: int) -> List[Dict]:
        """获取对话的所有消息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT role, agent_name, content, round_number, created_at
                   FROM messages
                   WHERE conversation_id = ?
                   ORDER BY round_number, created_at""",
                (conversation_id,)
            )

            messages = []
            for row in cursor.fetchall():
                messages.append({
                    'role': row[0],
                    'agent_name': row[1],
                    'content': row[2],
                    'round_number': row[3],
                    'created_at': row[4]
                })

            return messages

    def save_conclusion(self, conversation_id: int, content: str,
                       confidence_score: float = None):
        """保存对话结论"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO conclusions (conversation_id, content, confidence_score)
                   VALUES (?, ?, ?)""",
                (conversation_id, content, confidence_score)
            )
            conn.commit()

    def update_conclusion(self, conversation_id: int, content: str,
                         confidence_score: float = None):
        """更新对话结论"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """UPDATE conclusions
                   SET content = ?, confidence_score = ?, updated_at = CURRENT_TIMESTAMP
                   WHERE conversation_id = ?""",
                (content, confidence_score, conversation_id)
            )
            conn.commit()

    def get_conversation_list(self, limit: int = 10) -> List[Dict]:
        """获取对话列表"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT id, title, user_question, status, created_at, updated_at
                   FROM conversations
                   ORDER BY updated_at DESC
                   LIMIT ?""",
                (limit,)
            )

            conversations = []
            for row in cursor.fetchall():
                conversations.append({
                    'id': row[0],
                    'title': row[1],
                    'user_question': row[2],
                    'status': row[3],
                    'created_at': row[4],
                    'updated_at': row[5]
                })

            return conversations

    def update_conversation_status(self, conversation_id: int, status: str):
        """更新对话状态"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """UPDATE conversations
                   SET status = ?, updated_at = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (status, conversation_id)
            )
            conn.commit()

import os