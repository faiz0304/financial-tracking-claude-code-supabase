"""
Integration tests for the Supabase integration
"""

import unittest
from unittest.mock import Mock, patch
import uuid
from src.models.user_profile import UserProfile
from src.models.application_data import ApplicationData
from src.services.database_service import DatabaseService
from src.services.auth_service import AuthService


class TestIntegration(unittest.TestCase):
    """
    Integration tests for the main components
    """

    def setUp(self):
        """
        Set up test fixtures
        """
        self.user_id = str(uuid.uuid4())
        self.data_id = str(uuid.uuid4())

    @patch('src.storage.supabase_client.SupabaseClient.get_client')
    def test_user_profile_lifecycle(self, mock_get_client):
        """
        Test the complete lifecycle of a user profile: create, save, retrieve
        """
        # Mock the Supabase client response
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        mock_table = Mock()
        mock_client.table.return_value = mock_table

        # Mock responses for different operations
        mock_insert_response = Mock()
        mock_insert_response.data = [{'id': self.user_id, 'email': 'test@example.com'}]

        mock_select_response = Mock()
        mock_select_response.data = [{'id': self.user_id, 'email': 'test@example.com', 'username': 'testuser'}]

        # Configure the mock to return different responses based on the method called
        mock_table.upsert.return_value.execute.return_value = mock_insert_response
        mock_table.select.return_value.eq.return_value.execute.return_value = mock_select_response

        # Test the workflow
        db_service = DatabaseService()

        # Create a user profile
        profile = UserProfile(
            user_id=self.user_id,
            email="test@example.com",
            username="testuser"
        )

        # Save the profile
        save_result = db_service.save_user_profile(profile)
        self.assertTrue(save_result["success"])
        self.assertIsNotNone(save_result["data"])

        # Retrieve the profile
        retrieved_profile = db_service.get_user_profile(self.user_id)
        self.assertIsNotNone(retrieved_profile)
        self.assertEqual(retrieved_profile.email, 'test@example.com')

    @patch('src.storage.supabase_client.SupabaseClient.get_client')
    def test_application_data_lifecycle(self, mock_get_client):
        """
        Test the complete lifecycle of application data: create, save, retrieve, update, delete
        """
        # Mock the Supabase client response
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        mock_table = Mock()
        mock_client.table.return_value = mock_table

        # Mock responses
        mock_insert_response = Mock()
        mock_insert_response.data = [{'id': self.data_id, 'user_id': self.user_id, 'data_type': 'test', 'content': '{"key": "value"}'}]

        mock_select_response = Mock()
        mock_select_response.data = [{'id': self.data_id, 'user_id': self.user_id, 'data_type': 'test', 'content': '{"key": "value"}'}]

        mock_update_response = Mock()
        mock_update_response.data = [{'id': self.data_id, 'user_id': self.user_id, 'data_type': 'test', 'content': '{"key": "updated_value"}'}]

        mock_delete_response = Mock()
        mock_delete_response.data = []  # Empty response for delete

        # Configure the mock to return appropriate responses
        insert_chain = Mock()
        insert_chain.execute.return_value = mock_insert_response
        mock_table.insert.return_value = insert_chain

        select_chain = Mock()
        select_chain.eq.return_value.eq.return_value.execute.return_value = mock_select_response
        mock_table.select.return_value = select_chain

        update_chain = Mock()
        update_chain.eq.return_value.eq.return_value.execute.return_value = mock_update_response
        mock_table.update.return_value = update_chain

        delete_chain = Mock()
        delete_chain.eq.return_value.eq.return_value.execute.return_value = mock_delete_response
        mock_table.delete.return_value = delete_chain

        # Test the workflow
        db_service = DatabaseService()
        content = {"key": "value"}

        # Save data
        save_result = db_service.save_data(self.user_id, 'test', content, self.data_id)
        self.assertTrue(save_result["success"])
        self.assertIsNotNone(save_result["data"])

        # Fetch data
        fetched_data = db_service.fetch_user_data(self.user_id, 'test')
        self.assertIsNotNone(fetched_data)
        self.assertEqual(len(fetched_data), 1)

        # Update data
        updated_content = {"key": "updated_value"}
        update_result = db_service.update_data(self.data_id, self.user_id, updated_content)
        self.assertTrue(update_result["success"])

        # Delete data
        delete_result = db_service.delete_data(self.data_id, self.user_id)
        self.assertTrue(delete_result["success"])

    def test_offline_fallback_workflow(self):
        """
        Test the offline workflow when Supabase is unavailable
        """
        # This test simulates what happens when the Supabase connection fails
        # and the system falls back to local cache

        db_service = DatabaseService()
        content = {"key": "offline_value"}

        # This will fail to connect to Supabase but should queue the operation
        result = db_service.save_data(self.user_id, 'offline_test', content)

        # Even if online save fails, it should be queued for sync
        self.assertIsNotNone(result.get('queued_for_sync'))


if __name__ == '__main__':
    unittest.main()