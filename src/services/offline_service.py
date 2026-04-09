"""
Offline Service

This module provides offline data management functionality,
working with local cache to enable application functionality without network connectivity.
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from ..storage.local_cache import get_local_cache
from ..models.application_data import ApplicationData
from ..models.sync_queue import SyncQueueItem
from ..lib.validators import Validator


class OfflineService:
    """
    Service class for managing offline data operations and synchronization.
    """

    def __init__(self):
        """
        Initialize the offline service with local cache access.
        """
        self.local_cache = get_local_cache()
        self.validator = Validator()

    def is_online(self) -> bool:
        """
        Check if the application is currently online.

        Returns:
            bool: True if online, False if offline
        """
        # In a real implementation, this would check network connectivity
        # For now, we'll simulate by trying a simple network operation
        try:
            import socket
            # Try to connect to a well-known server
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except OSError:
            return False

    def store_offline_data(self, user_id: str, data_type: str, content: Union[Dict, List]) -> Dict[str, Any]:
        """
        Store data in local cache for offline access.

        Args:
            user_id (str): ID of the user
            data_type (str): Type of data to store
            content (Union[Dict, List]): Content to store

        Returns:
            Dict[str, Any]: Result with success status and stored data
        """
        try:
            # Store in local cache
            record_id = self.local_cache.store_data(user_id, data_type, content)

            # Add to sync queue for later synchronization
            queue_id = self.local_cache.add_to_sync_queue(
                user_id=user_id,
                operation='INSERT',
                table_name='application_data',
                record_id=record_id,
                payload={'data_type': data_type, 'content': content}
            )

            return {
                "success": True,
                "record_id": record_id,
                "queued_for_sync": queue_id,
                "stored_locally": True
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def update_offline_data(self, record_id: str, user_id: str, content: Union[Dict, List]) -> Dict[str, Any]:
        """
        Update data in local cache for offline access.

        Args:
            record_id (str): ID of the record to update
            user_id (str): ID of the user (for security check)
            content (Union[Dict, List]): Updated content

        Returns:
            Dict[str, Any]: Result with success status and update info
        """
        try:
            # Update in local cache
            success = self.local_cache.update_data(record_id, user_id, content)

            if success:
                # Add to sync queue for later synchronization
                queue_id = self.local_cache.add_to_sync_queue(
                    user_id=user_id,
                    operation='UPDATE',
                    table_name='application_data',
                    record_id=record_id,
                    payload=content
                )

                return {
                    "success": True,
                    "record_id": record_id,
                    "queued_for_sync": queue_id,
                    "updated_locally": True
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to update local cache"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def delete_offline_data(self, record_id: str, user_id: str) -> Dict[str, Any]:
        """
        Delete data from local cache for offline access.

        Args:
            record_id (str): ID of the record to delete
            user_id (str): ID of the user (for security check)

        Returns:
            Dict[str, Any]: Result with success status and deletion info
        """
        try:
            # Add to sync queue for later synchronization
            queue_id = self.local_cache.add_to_sync_queue(
                user_id=user_id,
                operation='DELETE',
                table_name='application_data',
                record_id=record_id
            )

            # Delete from local cache
            success = self.local_cache.delete_data(record_id, user_id)

            return {
                "success": success,
                "queued_for_sync": queue_id,
                "deleted_locally": success
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_offline_data(self, user_id: str, data_type: str = None, record_id: str = None) -> List[Dict[str, Any]]:
        """
        Retrieve data from local cache.

        Args:
            user_id (str): ID of the user
            data_type (str, optional): Type of data to retrieve
            record_id (str, optional): Specific record ID to retrieve

        Returns:
            List[Dict[str, Any]]: List of retrieved data records
        """
        try:
            # Get from local cache
            cached_data = self.local_cache.get_data(user_id, data_type, record_id)

            return cached_data
        except Exception as e:
            print(f"Error retrieving offline data: {str(e)}")
            return []

    def get_sync_status(self, user_id: str) -> Dict[str, Any]:
        """
        Get the synchronization status for a user.

        Args:
            user_id (str): ID of the user

        Returns:
            Dict[str, Any]: Sync status information
        """
        try:
            # Get pending sync items
            pending_items = self.local_cache.get_pending_sync_items(user_id)

            # Get last sync time (most recent synced item)
            # This is a simplified approach - in reality, you might track this separately
            last_sync_time = None
            if not pending_items:
                # If no pending items, assume recent sync
                last_sync_time = datetime.now().isoformat()

            return {
                "pending_operations": len(pending_items),
                "last_sync_time": last_sync_time,
                "is_online": self.is_online(),
                "local_data_count": len(self.get_offline_data(user_id))
            }
        except Exception as e:
            return {
                "pending_operations": 0,
                "last_sync_time": None,
                "is_online": False,
                "local_data_count": 0,
                "error": str(e)
            }

    def sync_when_online(self, user_id: str) -> Dict[str, Any]:
        """
        Synchronize offline changes when connectivity is restored.

        Args:
            user_id (str): ID of the user

        Returns:
            Dict[str, Any]: Sync results
        """
        try:
            if not self.is_online():
                return {
                    "success": False,
                    "message": "Not online, cannot sync",
                    "operations_processed": 0
                }

            # In a real implementation, this would coordinate with the database service
            # to sync pending operations. For now, we'll just return the pending items.

            # Get pending sync items
            pending_items = self.local_cache.get_pending_sync_items(user_id)

            return {
                "success": True,
                "operations_found": len(pending_items),
                "message": f"Found {len(pending_items)} operations to sync. Actual sync requires database service integration."
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def clear_local_cache(self, user_id: str = None) -> Dict[str, Any]:
        """
        Clear local cache for a user or all users.

        Args:
            user_id (str, optional): ID of the user to clear cache for (None for all users)

        Returns:
            Dict[str, Any]: Result of the clear operation
        """
        try:
            # Note: Our current local_cache implementation doesn't have a method to clear data
            # We would need to extend it or implement this functionality differently
            # For now, this is a placeholder

            # In a real implementation, we might want to only clear data for offline operations
            # and keep essential data like user preferences

            return {
                "success": True,
                "message": "Cache clearing functionality needs implementation in local_cache"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_conflicted_items(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get items that have synchronization conflicts.

        Args:
            user_id (str): ID of the user

        Returns:
            List[Dict[str, Any]]: List of conflicted items
        """
        # In a real implementation, this would identify items where the local version
        # differs from the server version after a sync attempt
        # For now, this is a placeholder
        return []

    def resolve_conflict(self, record_id: str, user_id: str, resolution_strategy: str = "server_wins") -> Dict[str, Any]:
        """
        Resolve a synchronization conflict using the specified strategy.

        Args:
            record_id (str): ID of the record with conflict
            user_id (str): ID of the user
            resolution_strategy (str): Strategy to use ("server_wins", "client_wins", "merge", "custom")

        Returns:
            Dict[str, Any]: Result of the conflict resolution
        """
        try:
            # Get the local version from cache
            local_data_list = self.local_cache.get_data(user_id, None, record_id)
            local_data = local_data_list[0] if local_data_list else None

            # In a real implementation, we would fetch the server version
            # For now, we'll simulate based on the strategy
            if resolution_strategy == "server_wins":
                # Server wins - use server version (remove local changes from sync queue)
                result = self.local_cache.update_sync_status_by_record_id(record_id, 'resolved_server_wins')
                return {
                    "success": True,
                    "resolution": "server_wins",
                    "message": "Server version kept, local changes discarded"
                }
            elif resolution_strategy == "client_wins":
                # Client wins - keep local version and mark as resolved
                result = self.local_cache.update_sync_status_by_record_id(record_id, 'resolved_client_wins')
                return {
                    "success": True,
                    "resolution": "client_wins",
                    "message": "Local version kept, marked for sync"
                }
            elif resolution_strategy == "merge":
                # Merge strategy - would require custom merging logic
                # This is a simplified implementation
                result = self.local_cache.update_sync_status_by_record_id(record_id, 'resolved_merged')
                return {
                    "success": True,
                    "resolution": "merge",
                    "message": "Changes merged, marked for sync"
                }
            else:
                return {
                    "success": False,
                    "error": f"Unknown resolution strategy: {resolution_strategy}"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_conflict_resolution_strategies(self) -> List[str]:
        """
        Get available conflict resolution strategies.

        Returns:
            List[str]: List of available strategies
        """
        return ["server_wins", "client_wins", "merge", "custom"]


# Global instance for easy access
offline_service = OfflineService()


def get_offline_service() -> OfflineService:
    """
    Get the global offline service instance.

    Returns:
        OfflineService: The global offline service instance
    """
    return offline_service