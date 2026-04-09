"""
Unit tests for services
"""

import unittest
from unittest.mock import Mock, patch
import uuid
from src.services.auth_service import AuthService
from src.services.database_service import DatabaseService


class TestServices(unittest.TestCase):
    """
    Test cases for services
    """

    def setUp(self):
        """
        Set up test fixtures
        """
        self.user_id = str(uuid.uuid4())

    def test_auth_service_initialization(self):
        """
        Test that AuthService can be initialized
        """
        auth_service = AuthService()
        self.assertIsNotNone(auth_service)

    def test_database_service_initialization(self):
        """
        Test that DatabaseService can be initialized
        """
        db_service = DatabaseService()
        self.assertIsNotNone(db_service)

    @patch('src.storage.supabase_client.SupabaseClient.get_client')
    def test_get_user_profile(self, mock_get_client):
        """
        Test getting a user profile
        """
        # Mock the Supabase client response
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        mock_table = Mock()
        mock_client.table.return_value = mock_table

        mock_response = Mock()
        mock_response.data = [{
            'id': self.user_id,
            'email': 'test@example.com',
            'username': 'testuser'
        }]
        mock_table.select().eq().execute.return_value = mock_response

        db_service = DatabaseService()
        profile = db_service.get_user_profile(self.user_id)

        self.assertIsNotNone(profile)
        self.assertEqual(profile.email, 'test@example.com')

    @patch('src.storage.supabase_client.SupabaseClient.get_client')
    def test_save_user_profile(self, mock_get_client):
        """
        Test saving a user profile
        """
        # Mock the Supabase client response
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        mock_table = Mock()
        mock_client.table.return_value = mock_table

        mock_response = Mock()
        mock_response.data = [{'id': self.user_id, 'email': 'test@example.com'}]
        mock_table.upsert().execute.return_value = mock_response

        from src.models.user_profile import UserProfile

        profile = UserProfile(
            user_id=self.user_id,
            email="test@example.com",
            username="testuser"
        )

        db_service = DatabaseService()
        result = db_service.save_user_profile(profile)

        self.assertTrue(result["success"])
        self.assertIsNotNone(result["data"])

    @patch('src.storage.supabase_client.SupabaseClient.get_client')
    def test_fetch_user_data(self, mock_get_client):
        """
        Test fetching user data
        """
        # Mock the Supabase client response
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        mock_table = Mock()
        mock_client.table.return_value = mock_table

        mock_response = Mock()
        mock_response.data = [{
            'id': str(uuid.uuid4()),
            'user_id': self.user_id,
            'data_type': 'transaction',
            'content': '{"amount": 100, "category": "food"}'
        }]
        mock_table.select().eq().eq().execute.return_value = mock_response

        db_service = DatabaseService()
        data = db_service.fetch_user_data(self.user_id, 'transaction')

        self.assertIsNotNone(data)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['data_type'], 'transaction')


if __name__ == '__main__':
    unittest.main()