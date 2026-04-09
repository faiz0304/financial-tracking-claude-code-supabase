"""
Database Service

This module provides database operations for the application,
interfacing with Supabase for cloud storage and local cache for offline access.
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import json
from ..storage.supabase_client import get_supabase_client
from ..storage.local_cache import get_local_cache
from ..models.user_profile import UserProfile
from ..models.application_data import ApplicationData
from ..models.sync_queue import SyncQueueItem, SyncQueueManager
from ..lib.validators import Validator


class DatabaseService:
    """
    Service class for database operations using Supabase as the primary database
    and local cache for offline functionality.
    """

    def __init__(self):
        """
        Initialize the database service with Supabase client and local cache.
        """
        self.supabase = get_supabase_client()
        self.local_cache = get_local_cache()
        self.validator = Validator()
        self.sync_manager = SyncQueueManager()

    def connect(self):
        """
        Connect to the Supabase database.
        """
        return self.supabase.get_client()

    def fetch_user_data(self, user_id: str, data_type: str = None) -> List[Dict[str, Any]]:
        """
        Fetch user data from the database with fallback to local cache if offline.

        Args:
            user_id (str): The ID of the user whose data to fetch
            data_type (str, optional): Type of data to fetch (e.g., 'transaction', 'note')

        Returns:
            List[Dict[str, Any]]: List of data records
        """
        try:
            # Try to fetch from Supabase
            table = self.supabase.get_table('application_data')

            query = table.select('*').eq('user_id', user_id)
            if data_type:
                query = query.eq('data_type', data_type)

            response = query.execute()
            data = response.data

            # If successful, also update local cache
            if data:
                for item in data:
                    # Store in local cache
                    self.local_cache.store_data(
                        user_id=item['user_id'],
                        data_type=item['data_type'],
                        content=json.loads(item['content']) if isinstance(item['content'], str) else item['content'],
                        record_id=item['id']
                    )

            return data
        except Exception as e:
            print(f"Error fetching data from Supabase: {str(e)}. Falling back to local cache.")
            # Fallback to local cache
            return self.local_cache.get_data(user_id, data_type)

    def save_data(self, user_id: str, data_type: str, content: Union[Dict, List],
                  record_id: str = None) -> Dict[str, Any]:
        """
        Save data to the database with local cache synchronization.

        Args:
            user_id (str): The ID of the user
            data_type (str): Type of data to save
            content (Union[Dict, List]): Content to save
            record_id (str, optional): Record ID for updates

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'data', and 'error' keys
        """
        import uuid

        try:
            # Generate a new ID if not provided
            record_id = record_id or str(uuid.uuid4())

            # Try to save to Supabase
            table = self.supabase.get_table('application_data')

            data_to_save = {
                'id': record_id,
                'user_id': user_id,
                'data_type': data_type,
                'content': json.dumps(content) if isinstance(content, (dict, list)) else content
            }

            if record_id:
                # Update existing record
                response = table.upsert(data_to_save).execute()
            else:
                # Insert new record
                response = table.insert(data_to_save).execute()

            result_data = response.data[0] if response.data else data_to_save

            # Update local cache
            self.local_cache.store_data(
                user_id=user_id,
                data_type=data_type,
                content=content,
                record_id=record_id
            )

            return {
                "success": True,
                "data": result_data,
                "error": None
            }
        except Exception as e:
            print(f"Error saving data to Supabase: {str(e)}. Adding to sync queue for later.")

            # If online save fails, add to sync queue for offline operation
            queue_id = self.local_cache.add_to_sync_queue(
                user_id=user_id,
                operation='INSERT' if not record_id else 'UPDATE',
                table_name='application_data',
                record_id=record_id or str(uuid.uuid4()),
                payload={'data_type': data_type, 'content': content}
            )

            return {
                "success": False,
                "data": None,
                "error": str(e),
                "queued_for_sync": queue_id
            }

    def update_data(self, record_id: str, user_id: str, content: Union[Dict, List]) -> Dict[str, Any]:
        """
        Update existing data in the database.

        Args:
            record_id (str): The ID of the record to update
            user_id (str): The ID of the user (for security check)
            content (Union[Dict, List]): Updated content

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'data', and 'error' keys
        """
        try:
            # Try to update in Supabase
            table = self.supabase.get_table('application_data')

            data_to_update = {
                'content': json.dumps(content) if isinstance(content, (dict, list)) else content,
                'updated_at': datetime.now().isoformat()
            }

            response = table.update(data_to_update).eq('id', record_id).eq('user_id', user_id).execute()

            if response.data:
                result_data = response.data[0]

                # Update local cache
                self.local_cache.update_data(
                    record_id=record_id,
                    user_id=user_id,
                    content=content
                )

                return {
                    "success": True,
                    "data": result_data,
                    "error": None
                }
            else:
                return {
                    "success": False,
                    "data": None,
                    "error": "Record not found or unauthorized"
                }
        except Exception as e:
            print(f"Error updating data in Supabase: {str(e)}. Adding to sync queue for later.")

            # If online update fails, add to sync queue for offline operation
            queue_id = self.local_cache.add_to_sync_queue(
                user_id=user_id,
                operation='UPDATE',
                table_name='application_data',
                record_id=record_id,
                payload={'content': content}
            )

            return {
                "success": False,
                "data": None,
                "error": str(e),
                "queued_for_sync": queue_id
            }

    def delete_data(self, record_id: str, user_id: str) -> Dict[str, Any]:
        """
        Delete data from the database.

        Args:
            record_id (str): The ID of the record to delete
            user_id (str): The ID of the user (for security check)

        Returns:
            Dict[str, Any]: Result dictionary with 'success' and 'error' keys
        """
        try:
            # Try to delete from Supabase
            table = self.supabase.get_table('application_data')

            response = table.delete().eq('id', record_id).eq('user_id', user_id).execute()

            # Delete from local cache
            cache_success = self.local_cache.delete_data(record_id, user_id)

            if response.data is not None or cache_success:
                return {
                    "success": True,
                    "error": None
                }
            else:
                return {
                    "success": False,
                    "error": "Record not found or unauthorized"
                }
        except Exception as e:
            print(f"Error deleting data from Supabase: {str(e)}. Adding to sync queue for later.")

            # If online delete fails, add to sync queue for offline operation
            queue_id = self.local_cache.add_to_sync_queue(
                user_id=user_id,
                operation='DELETE',
                table_name='application_data',
                record_id=record_id
            )

            return {
                "success": False,
                "error": str(e),
                "queued_for_sync": queue_id
            }

    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """
        Get user profile from the database.

        Args:
            user_id (str): The ID of the user

        Returns:
            Optional[UserProfile]: User profile if found, None otherwise
        """
        try:
            # Try to fetch from Supabase
            table = self.supabase.get_table('profiles')
            response = table.select('*').eq('id', user_id).execute()

            if response.data:
                profile_data = response.data[0]
                return UserProfile.from_dict(profile_data)

            return None
        except Exception as e:
            print(f"Error fetching user profile from Supabase: {str(e)}")
            return None

    def save_user_profile(self, profile: UserProfile) -> Dict[str, Any]:
        """
        Save user profile to the database.

        Args:
            profile (UserProfile): User profile to save

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'data', and 'error' keys
        """
        try:
            validation_result = profile.validate()
            if not validation_result["valid"]:
                return {
                    "success": False,
                    "data": None,
                    "error": "; ".join(validation_result["errors"])
                }

            # Try to save to Supabase
            table = self.supabase.get_table('profiles')

            profile_data = profile.to_dict()
            response = table.upsert(profile_data).execute()

            return {
                "success": True,
                "data": response.data[0] if response.data else profile_data,
                "error": None
            }
        except Exception as e:
            return {
                "success": False,
                "data": None,
                "error": str(e)
            }

    def get_pending_sync_items(self, user_id: str = None) -> List[SyncQueueItem]:
        """
        Get pending sync items from the local cache.

        Args:
            user_id (str, optional): Filter by user ID

        Returns:
            List[SyncQueueItem]: List of pending sync items
        """
        pending_items = self.local_cache.get_pending_sync_items(user_id)

        sync_items = []
        for item_data in pending_items:
            sync_item = SyncQueueItem.from_dict(item_data)
            sync_items.append(sync_item)

        return sync_items

    def execute_sync(self, user_id: str) -> Dict[str, Any]:
        """
        Execute pending sync operations for a user.

        Args:
            user_id (str): The ID of the user

        Returns:
            Dict[str, Any]: Result dictionary with sync statistics
        """
        pending_items = self.get_pending_sync_items(user_id)
        successful_ops = 0
        failed_ops = 0

        for item in pending_items:
            # Update status to syncing
            self.local_cache.update_sync_status(item.id, 'syncing')

            try:
                if item.operation == 'INSERT':
                    result = self.save_data(
                        user_id=item.user_id,
                        data_type=item.payload.get('data_type'),
                        content=item.payload.get('content'),
                        record_id=item.record_id
                    )
                elif item.operation == 'UPDATE':
                    result = self.update_data(
                        record_id=item.record_id,
                        user_id=item.user_id,
                        content=item.payload
                    )
                elif item.operation == 'DELETE':
                    result = self.delete_data(
                        record_id=item.record_id,
                        user_id=item.user_id
                    )
                else:
                    raise ValueError(f"Unknown operation: {item.operation}")

                if result["success"]:
                    # Update status to completed
                    self.local_cache.update_sync_status(item.id, 'completed')
                    successful_ops += 1
                else:
                    # Update status to failed
                    self.local_cache.update_sync_status(item.id, 'failed')
                    failed_ops += 1

            except Exception as e:
                # Update status to failed
                self.local_cache.update_sync_status(item.id, 'failed')
                failed_ops += 1
                print(f"Sync operation failed for item {item.id}: {str(e)}")

        return {
            "operations_processed": len(pending_items),
            "successful_operations": successful_ops,
            "failed_operations": failed_ops,
            "sync_time": datetime.now().isoformat()
        }


# Global instance for easy access
database_service = DatabaseService()


def get_database_service() -> DatabaseService:
    """
    Get the global database service instance.

    Returns:
        DatabaseService: The global database service instance
    """
    return database_service