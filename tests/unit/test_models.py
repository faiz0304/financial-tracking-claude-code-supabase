"""
Unit tests for models
"""

import unittest
import uuid
from src.models.user_profile import UserProfile
from src.models.application_data import ApplicationData
from src.models.sync_queue import SyncQueueItem


class TestModels(unittest.TestCase):
    """
    Test cases for data models
    """

    def setUp(self):
        """
        Set up test fixtures
        """
        self.user_id = str(uuid.uuid4())
        self.record_id = str(uuid.uuid4())

    def test_user_profile_creation(self):
        """
        Test creating a user profile
        """
        profile = UserProfile(
            user_id=self.user_id,
            email="test@example.com",
            username="testuser",
            full_name="Test User"
        )

        self.assertEqual(profile.email, "test@example.com")
        self.assertEqual(profile.username, "testuser")
        self.assertEqual(profile.full_name, "Test User")
        self.assertEqual(profile.id, self.user_id)

    def test_user_profile_validation(self):
        """
        Test user profile validation
        """
        profile = UserProfile(
            user_id=self.user_id,
            email="invalid-email",  # Invalid email
            username="testuser"
        )

        validation_result = profile.validate()
        self.assertFalse(validation_result["valid"])
        self.assertIn("Invalid email format", validation_result["errors"])

    def test_application_data_creation(self):
        """
        Test creating application data
        """
        content = {"amount": 100, "category": "food"}
        data = ApplicationData(
            user_id=self.user_id,
            data_type="transaction",
            content=content
        )

        self.assertEqual(data.user_id, self.user_id)
        self.assertEqual(data.data_type, "transaction")
        self.assertEqual(data.content, content)
        self.assertEqual(data.version, 1)

    def test_application_data_validation(self):
        """
        Test application data validation
        """
        data = ApplicationData(
            user_id="invalid-uuid",  # Invalid UUID
            data_type=None,  # Missing type
            content=None  # Missing content
        )

        validation_result = data.validate()
        self.assertFalse(validation_result["valid"])
        self.assertTrue(len(validation_result["errors"]) > 0)

    def test_sync_queue_item_creation(self):
        """
        Test creating a sync queue item
        """
        payload = {"data_type": "transaction", "content": {"amount": 100}}
        item = SyncQueueItem(
            user_id=self.user_id,
            operation="INSERT",
            table_name="application_data",
            record_id=self.record_id,
            payload=payload
        )

        self.assertEqual(item.user_id, self.user_id)
        self.assertEqual(item.operation, "INSERT")
        self.assertEqual(item.table_name, "application_data")
        self.assertEqual(item.record_id, self.record_id)
        self.assertEqual(item.payload, payload)
        self.assertEqual(item.status, "pending")

    def test_sync_queue_item_validation(self):
        """
        Test sync queue item validation
        """
        item = SyncQueueItem(
            user_id="invalid-uuid",  # Invalid UUID
            operation="INVALID_OP",  # Invalid operation
            table_name=None,  # Missing table name
            record_id="invalid-record-id"  # Invalid record ID
        )

        validation_result = item.validate()
        self.assertFalse(validation_result["valid"])
        self.assertTrue(len(validation_result["errors"]) > 0)


if __name__ == '__main__':
    unittest.main()