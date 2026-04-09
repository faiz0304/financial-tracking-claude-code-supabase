"""
Local Cache Implementation

This module provides local caching functionality for offline data storage
and synchronization when connectivity is restored.
"""

import json
import sqlite3
import os
from typing import Any, Dict, List, Optional, Union
from datetime import datetime
from pathlib import Path


class LocalCache:
    """
    A class to manage local caching of data for offline access and synchronization.
    Uses SQLite for persistent local storage.
    """

    def __init__(self, db_path: str = "local_cache.db"):
        """
        Initialize the local cache with a SQLite database.

        Args:
            db_path (str): Path to the SQLite database file
        """
        self.db_path = db_path
        self.connection = None
        self.init_db()

    def init_db(self):
        """
        Initialize the database connection and create required tables.
        """
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row  # This allows us to access columns by name

        # Create tables if they don't exist
        cursor = self.connection.cursor()

        # Table for cached application data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cached_data (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                data_type TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                version INTEGER DEFAULT 1
            )
        """)

        # Table for sync queue (offline operations to be synced when online)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sync_queue (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                operation TEXT NOT NULL, -- INSERT, UPDATE, DELETE
                table_name TEXT NOT NULL,
                record_id TEXT NOT NULL,
                payload TEXT,
                status TEXT DEFAULT 'pending', -- pending, syncing, completed, failed
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                synced_at TIMESTAMP
            )
        """)

        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_cached_data_user_id ON cached_data(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_cached_data_type ON cached_data(data_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sync_queue_user_id ON sync_queue(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sync_queue_status ON sync_queue(status)")

        self.connection.commit()

    def store_data(self, user_id: str, data_type: str, content: Union[Dict, List], record_id: Optional[str] = None) -> str:
        """
        Store data in the local cache.

        Args:
            user_id (str): The ID of the user
            data_type (str): The type of data (e.g., 'transaction', 'note')
            content (Union[Dict, List]): The content to store
            record_id (Optional[str]): Optional record ID, if None a new one will be generated

        Returns:
            str: The ID of the stored record
        """
        import uuid
        record_id = record_id or str(uuid.uuid4())

        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO cached_data (id, user_id, data_type, content, updated_at, version)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, COALESCE((SELECT version FROM cached_data WHERE id = ?), 0) + 1)
        """, (record_id, user_id, data_type, json.dumps(content), record_id))

        self.connection.commit()
        return record_id

    def get_data(self, user_id: str, data_type: str = None, record_id: str = None) -> List[Dict]:
        """
        Retrieve data from the local cache.

        Args:
            user_id (str): The ID of the user
            data_type (str, optional): The type of data to retrieve
            record_id (str, optional): Specific record ID to retrieve

        Returns:
            List[Dict]: List of cached data records
        """
        cursor = self.connection.cursor()

        query = "SELECT * FROM cached_data WHERE user_id = ?"
        params = [user_id]

        if data_type:
            query += " AND data_type = ?"
            params.append(data_type)

        if record_id:
            query += " AND id = ?"
            params.append(record_id)

        query += " ORDER BY updated_at DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        # Convert rows to dictionaries
        result = []
        for row in rows:
            result.append({
                'id': row['id'],
                'user_id': row['user_id'],
                'data_type': row['data_type'],
                'content': json.loads(row['content']),
                'created_at': row['created_at'],
                'updated_at': row['updated_at'],
                'version': row['version']
            })

        return result

    def update_data(self, record_id: str, user_id: str, content: Union[Dict, List]) -> bool:
        """
        Update data in the local cache.

        Args:
            record_id (str): The ID of the record to update
            user_id (str): The ID of the user (for security check)
            content (Union[Dict, List]): The updated content

        Returns:
            bool: True if the update was successful, False otherwise
        """
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE cached_data
            SET content = ?, updated_at = CURRENT_TIMESTAMP, version = version + 1
            WHERE id = ? AND user_id = ?
        """, (json.dumps(content), record_id, user_id))

        self.connection.commit()
        return cursor.rowcount > 0

    def delete_data(self, record_id: str, user_id: str) -> bool:
        """
        Delete data from the local cache.

        Args:
            record_id (str): The ID of the record to delete
            user_id (str): The ID of the user (for security check)

        Returns:
            bool: True if the deletion was successful, False otherwise
        """
        cursor = self.connection.cursor()
        cursor.execute("""
            DELETE FROM cached_data
            WHERE id = ? AND user_id = ?
        """, (record_id, user_id))

        self.connection.commit()
        return cursor.rowcount > 0

    def add_to_sync_queue(self, user_id: str, operation: str, table_name: str, record_id: str,
                         payload: Union[Dict, List, None] = None) -> str:
        """
        Add an operation to the sync queue for later synchronization.

        Args:
            user_id (str): The ID of the user
            operation (str): The operation type (INSERT, UPDATE, DELETE)
            table_name (str): The name of the table to sync to
            record_id (str): The ID of the record to sync
            payload (Union[Dict, List, None]): The data payload for INSERT/UPDATE operations

        Returns:
            str: The ID of the sync queue entry
        """
        import uuid
        queue_id = str(uuid.uuid4())

        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO sync_queue (id, user_id, operation, table_name, record_id, payload)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (queue_id, user_id, operation.upper(), table_name, record_id, json.dumps(payload) if payload else None))

        self.connection.commit()
        return queue_id

    def get_pending_sync_items(self, user_id: str = None) -> List[Dict]:
        """
        Get pending sync items from the queue.

        Args:
            user_id (str, optional): Filter by user ID

        Returns:
            List[Dict]: List of pending sync items
        """
        cursor = self.connection.cursor()

        query = "SELECT * FROM sync_queue WHERE status = 'pending'"
        params = []

        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)

        query += " ORDER BY created_at ASC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        # Convert rows to dictionaries
        result = []
        for row in rows:
            result.append({
                'id': row['id'],
                'user_id': row['user_id'],
                'operation': row['operation'],
                'table_name': row['table_name'],
                'record_id': row['record_id'],
                'payload': json.loads(row['payload']) if row['payload'] else None,
                'status': row['status'],
                'created_at': row['created_at'],
                'synced_at': row['synced_at']
            })

        return result

    def update_sync_status(self, queue_id: str, status: str, synced_at: str = None) -> bool:
        """
        Update the status of a sync queue item.

        Args:
            queue_id (str): The ID of the sync queue item
            status (str): The new status (pending, syncing, completed, failed)
            synced_at (str, optional): The timestamp of sync completion

        Returns:
            bool: True if the update was successful, False otherwise
        """
        cursor = self.connection.cursor()

        if status == 'completed':
            synced_at = synced_at or datetime.now().isoformat()
            cursor.execute("""
                UPDATE sync_queue
                SET status = ?, synced_at = ?
                WHERE id = ?
            """, (status, synced_at, queue_id))
        else:
            cursor.execute("""
                UPDATE sync_queue
                SET status = ?
                WHERE id = ?
            """, (status, queue_id))

        self.connection.commit()
        return cursor.rowcount > 0

    def update_sync_status_by_record_id(self, record_id: str, status: str, synced_at: str = None) -> bool:
        """
        Update the status of sync queue items by record ID.

        Args:
            record_id (str): The ID of the record
            status (str): The new status (pending, syncing, completed, failed, resolved_*)
            synced_at (str, optional): The timestamp of sync completion

        Returns:
            bool: True if the update was successful, False otherwise
        """
        cursor = self.connection.cursor()

        if status.startswith('resolved_'):
            # For resolved statuses, we set synced_at to current time
            synced_at = synced_at or datetime.now().isoformat()
            cursor.execute("""
                UPDATE sync_queue
                SET status = ?, synced_at = ?
                WHERE record_id = ?
            """, (status, synced_at, record_id))
        else:
            cursor.execute("""
                UPDATE sync_queue
                SET status = ?
                WHERE record_id = ?
            """, (status, record_id))

        self.connection.commit()
        return cursor.rowcount > 0

    def clear_sync_queue(self, user_id: str = None) -> int:
        """
        Clear completed sync items from the queue.

        Args:
            user_id (str, optional): Filter by user ID

        Returns:
            int: Number of items removed
        """
        cursor = self.connection.cursor()

        query = "DELETE FROM sync_queue WHERE status = 'completed'"
        params = []

        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)

        cursor.execute(query, params)
        self.connection.commit()

        return cursor.rowcount

    def close(self):
        """
        Close the database connection.
        """
        if self.connection:
            self.connection.close()


# Global instance for easy access
local_cache = LocalCache()


def get_local_cache() -> LocalCache:
    """
    Get the global local cache instance.

    Returns:
        LocalCache: The global local cache instance
    """
    return local_cache