"""
Sync Queue Model

This module defines the Sync Queue entity for managing offline changes
awaiting synchronization with the server.
"""

from typing import Optional, Dict, Any, Union, List
from datetime import datetime
import uuid
from ..lib.validators import Validator


class SyncQueueItem:
    """
    Represents a sync queue item for managing offline changes awaiting synchronization.
    """

    def __init__(self, item_id: str = None, user_id: str = None, operation: str = None,
                 table_name: str = None, record_id: str = None, payload: Union[Dict, List] = None,
                 status: str = "pending", created_at: str = None, synced_at: str = None):
        """
        Initialize a Sync Queue Item instance.

        Args:
            item_id (str): Unique identifier for the sync queue item (UUID)
            user_id (str): ID of the user who owns this sync item
            operation (str): Type of operation (INSERT, UPDATE, DELETE)
            table_name (str): Name of the affected table
            record_id (str): ID of the affected record
            payload (Union[Dict, List]): Content of the change for INSERT/UPDATE operations
            status (str): Current status (pending, syncing, completed, failed)
            created_at (str): ISO format timestamp of creation
            synced_at (str): ISO format timestamp of sync completion
        """
        self.id = item_id or str(uuid.uuid4())
        self.user_id = user_id
        self.operation = operation.upper() if operation else None
        self.table_name = table_name
        self.record_id = record_id
        self.payload = payload
        self.status = status.lower()
        self.created_at = created_at or datetime.now().isoformat()
        self.synced_at = synced_at

    def validate(self) -> Dict[str, Any]:
        """
        Validate the sync queue item.

        Returns:
            Dict[str, Any]: Dictionary with 'valid' boolean and 'errors' list
        """
        errors = []

        # Validate user_id
        if not self.user_id:
            errors.append("User ID is required")
        elif not Validator.validate_uuid(self.user_id):
            errors.append("Invalid user ID format")

        # Validate operation
        if not self.operation:
            errors.append("Operation is required")
        elif self.operation not in ["INSERT", "UPDATE", "DELETE"]:
            errors.append("Operation must be one of: INSERT, UPDATE, DELETE")

        # Validate table_name
        if not self.table_name:
            errors.append("Table name is required")

        # Validate record_id
        if not self.record_id:
            errors.append("Record ID is required")
        elif not Validator.validate_uuid(self.record_id):
            errors.append("Invalid record ID format")

        # Validate status
        if self.status not in ["pending", "syncing", "completed", "failed"]:
            errors.append("Status must be one of: pending, syncing, completed, failed")

        # Validate payload for INSERT/UPDATE operations
        if self.operation in ["INSERT", "UPDATE"] and self.payload is None:
            errors.append("Payload is required for INSERT and UPDATE operations")
        elif self.payload is not None and not Validator.validate_json(self.payload):
            errors.append("Payload must be valid JSON")

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the sync queue item to a dictionary representation.

        Returns:
            Dict[str, Any]: Dictionary representation of the sync queue item
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "operation": self.operation,
            "table_name": self.table_name,
            "record_id": self.record_id,
            "payload": self.payload,
            "status": self.status,
            "created_at": self.created_at,
            "synced_at": self.synced_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SyncQueueItem':
        """
        Create a SyncQueueItem instance from a dictionary.

        Args:
            data (Dict[str, Any]): Dictionary containing sync queue item data

        Returns:
            SyncQueueItem: New SyncQueueItem instance
        """
        return cls(
            item_id=data.get('id'),
            user_id=data.get('user_id'),
            operation=data.get('operation'),
            table_name=data.get('table_name'),
            record_id=data.get('record_id'),
            payload=data.get('payload'),
            status=data.get('status', 'pending'),
            created_at=data.get('created_at'),
            synced_at=data.get('synced_at')
        )

    def update_status(self, status: str, synced_at: str = None) -> bool:
        """
        Update the status of the sync queue item.

        Args:
            status (str): New status (pending, syncing, completed, failed)
            synced_at (str, optional): Timestamp of sync completion

        Returns:
            bool: True if update was successful, False if validation failed
        """
        if status not in ["pending", "syncing", "completed", "failed"]:
            return False

        self.status = status.lower()
        if status == "completed":
            self.synced_at = synced_at or datetime.now().isoformat()

        return True

    def __str__(self) -> str:
        """
        String representation of the sync queue item.

        Returns:
            str: String representation
        """
        return f"SyncQueueItem(id={self.id}, user_id={self.user_id}, operation={self.operation}, status={self.status})"

    def __repr__(self) -> str:
        """
        Detailed string representation of the sync queue item.

        Returns:
            str: Detailed string representation
        """
        return self.__str__()


class SyncQueueManager:
    """
    Manager class for handling sync queue items and related operations.
    """

    def __init__(self):
        """
        Initialize the sync queue manager.
        """
        self.validator = Validator()

    def create_item(self, user_id: str, operation: str, table_name: str, record_id: str,
                    payload: Union[Dict, List] = None) -> Dict[str, Any]:
        """
        Create a new sync queue item with validation.

        Args:
            user_id (str): ID of the user who owns this sync item
            operation (str): Type of operation (INSERT, UPDATE, DELETE)
            table_name (str): Name of the affected table
            record_id (str): ID of the affected record
            payload (Union[Dict, List], optional): Content of the change for INSERT/UPDATE operations

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'item', and 'errors' keys
        """
        item = SyncQueueItem(
            user_id=user_id,
            operation=operation,
            table_name=table_name,
            record_id=record_id,
            payload=payload
        )

        validation_result = item.validate()

        if validation_result["valid"]:
            return {
                "success": True,
                "item": item,
                "errors": []
            }
        else:
            return {
                "success": False,
                "item": item,
                "errors": validation_result["errors"]
            }

    def validate_operation(self, operation: str) -> bool:
        """
        Validate if the operation is allowed.

        Args:
            operation (str): The operation to validate

        Returns:
            bool: True if the operation is valid, False otherwise
        """
        # Define allowed operations
        allowed_operations = ["INSERT", "UPDATE", "DELETE"]

        return operation.upper() in allowed_operations