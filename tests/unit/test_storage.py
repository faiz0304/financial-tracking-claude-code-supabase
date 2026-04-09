"""
Unit tests for storage components
"""

import unittest
import tempfile
import os
from src.storage.local_cache import LocalCache


class TestStorage(unittest.TestCase):
    """
    Test cases for storage components
    """

    def setUp(self):
        """
        Set up test fixtures
        """
        # Create a temporary database file for testing
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp()
        self.cache = LocalCache(db_path=self.temp_db_path)

    def tearDown(self):
        """
        Clean up after tests
        """
        self.cache.close()
        os.close(self.temp_db_fd)
        os.unlink(self.temp_db_path)

    def test_store_and_retrieve_data(self):
        """
        Test storing and retrieving data from local cache
        """
        user_id = "test_user_123"
        data_type = "test_type"
        content = {"key": "value", "number": 42}

        # Store data
        record_id = self.cache.store_data(user_id, data_type, content)

        # Retrieve data
        retrieved_data = self.cache.get_data(user_id, data_type)

        self.assertEqual(len(retrieved_data), 1)
        self.assertEqual(retrieved_data[0]['user_id'], user_id)
        self.assertEqual(retrieved_data[0]['data_type'], data_type)
        self.assertEqual(retrieved_data[0]['content'], content)

    def test_update_data(self):
        """
        Test updating data in local cache
        """
        user_id = "test_user_123"
        data_type = "test_type"
        initial_content = {"key": "value", "number": 42}
        updated_content = {"key": "new_value", "number": 84}

        # Store initial data
        record_id = self.cache.store_data(user_id, data_type, initial_content)

        # Update data
        success = self.cache.update_data(record_id, user_id, updated_content)

        self.assertTrue(success)

        # Retrieve and verify updated data
        retrieved_data = self.cache.get_data(user_id, data_type, record_id)
        self.assertEqual(len(retrieved_data), 1)
        self.assertEqual(retrieved_data[0]['content'], updated_content)

    def test_delete_data(self):
        """
        Test deleting data from local cache
        """
        user_id = "test_user_123"
        data_type = "test_type"
        content = {"key": "value"}

        # Store data
        record_id = self.cache.store_data(user_id, data_type, content)

        # Verify data exists
        retrieved_before = self.cache.get_data(user_id, data_type, record_id)
        self.assertEqual(len(retrieved_before), 1)

        # Delete data
        success = self.cache.delete_data(record_id, user_id)
        self.assertTrue(success)

        # Verify data is deleted
        retrieved_after = self.cache.get_data(user_id, data_type, record_id)
        self.assertEqual(len(retrieved_after), 0)

    def test_sync_queue_operations(self):
        """
        Test sync queue operations in local cache
        """
        user_id = "test_user_123"
        operation = "INSERT"
        table_name = "test_table"
        record_id = "test_record_123"
        payload = {"field": "value"}

        # Add to sync queue
        queue_id = self.cache.add_to_sync_queue(user_id, operation, table_name, record_id, payload)

        # Get pending sync items
        pending_items = self.cache.get_pending_sync_items(user_id)

        self.assertEqual(len(pending_items), 1)
        self.assertEqual(pending_items[0]['user_id'], user_id)
        self.assertEqual(pending_items[0]['operation'], operation)
        self.assertEqual(pending_items[0]['table_name'], table_name)
        self.assertEqual(pending_items[0]['record_id'], record_id)
        self.assertEqual(pending_items[0]['payload'], payload)
        self.assertEqual(pending_items[0]['status'], 'pending')

    def test_update_sync_status(self):
        """
        Test updating sync status
        """
        user_id = "test_user_123"
        operation = "INSERT"
        table_name = "test_table"
        record_id = "test_record_123"

        # Add to sync queue
        queue_id = self.cache.add_to_sync_queue(user_id, operation, table_name, record_id)

        # Update status
        success = self.cache.update_sync_status(queue_id, 'completed')
        self.assertTrue(success)

        # Get pending sync items (should be empty now)
        pending_items = self.cache.get_pending_sync_items(user_id)
        self.assertEqual(len(pending_items), 0)

        # Get all items to check status
        all_cursor = self.cache.connection.cursor()
        all_cursor.execute("SELECT * FROM sync_queue WHERE id = ?", (queue_id,))
        all_items = all_cursor.fetchall()
        self.assertEqual(len(all_items), 1)
        self.assertEqual(all_items[0]['status'], 'completed')


if __name__ == '__main__':
    unittest.main()