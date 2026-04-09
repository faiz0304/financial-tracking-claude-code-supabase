"""
Application Data Model

This module defines the Application Data entity with validation and data handling.
"""

from typing import Optional, Dict, Any, Union, List
from datetime import datetime
import uuid
from ..lib.validators import Validator


class ApplicationData:
    """
    Represents application data in the system with validation and data handling.
    """

    def __init__(self, data_id: str = None, user_id: str = None, data_type: str = None,
                 content: Union[Dict, List] = None, created_at: str = None,
                 updated_at: str = None, version: int = 1):
        """
        Initialize an Application Data instance.

        Args:
            data_id (str): Unique identifier for the data record (UUID)
            user_id (str): ID of the user who owns this data
            data_type (str): Type of data (e.g., 'transaction', 'note', 'setting')
            content (Union[Dict, List]): Actual data payload
            created_at (str): ISO format timestamp of creation
            updated_at (str): ISO format timestamp of last update
            version (int): Version number for conflict resolution
        """
        self.id = data_id or str(uuid.uuid4())
        self.user_id = user_id
        self.data_type = data_type
        self.content = content or {}
        self.created_at = created_at or datetime.now().isoformat()
        self.updated_at = updated_at or datetime.now().isoformat()
        self.version = version

    def validate(self) -> Dict[str, Any]:
        """
        Validate the application data.

        Returns:
            Dict[str, Any]: Dictionary with 'valid' boolean and 'errors' list
        """
        errors = []

        # Validate user_id
        if not self.user_id:
            errors.append("User ID is required")
        elif not Validator.validate_uuid(self.user_id):
            errors.append("Invalid user ID format")

        # Validate data_type
        if not self.data_type:
            errors.append("Data type is required")
        elif not isinstance(self.data_type, str):
            errors.append("Data type must be a string")

        # Validate content
        if self.content is None:
            errors.append("Content is required")
        elif not Validator.validate_json(self.content):
            errors.append("Content must be valid JSON")

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the application data to a dictionary representation.

        Returns:
            Dict[str, Any]: Dictionary representation of the application data
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "data_type": self.data_type,
            "content": self.content,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "version": self.version
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ApplicationData':
        """
        Create an ApplicationData instance from a dictionary.

        Args:
            data (Dict[str, Any]): Dictionary containing application data

        Returns:
            ApplicationData: New ApplicationData instance
        """
        return cls(
            data_id=data.get('id'),
            user_id=data.get('user_id'),
            data_type=data.get('data_type'),
            content=data.get('content'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at'),
            version=data.get('version', 1)
        )

    def update(self, content: Union[Dict, List] = None, data_type: str = None) -> bool:
        """
        Update application data fields with validation.

        Args:
            content (Union[Dict, List], optional): New content to update
            data_type (str, optional): New data type to update

        Returns:
            bool: True if update was successful, False if validation failed
        """
        # Update fields if provided
        if content is not None:
            self.content = content
        if data_type is not None:
            self.data_type = data_type

        # Update timestamp and version
        self.updated_at = datetime.now().isoformat()
        self.version += 1

        # Validate the updated data
        validation_result = self.validate()
        return validation_result["valid"]

    def __str__(self) -> str:
        """
        String representation of the application data.

        Returns:
            str: String representation
        """
        return f"ApplicationData(id={self.id}, user_id={self.user_id}, data_type={self.data_type})"

    def __repr__(self) -> str:
        """
        Detailed string representation of the application data.

        Returns:
            str: Detailed string representation
        """
        return self.__str__()


class ApplicationDataManager:
    """
    Manager class for handling multiple application data records and related operations.
    """

    def __init__(self):
        """
        Initialize the application data manager.
        """
        self.validator = Validator()

    def create_data(self, user_id: str, data_type: str, content: Union[Dict, List]) -> Dict[str, Any]:
        """
        Create a new application data record with validation.

        Args:
            user_id (str): ID of the user who owns this data
            data_type (str): Type of data (e.g., 'transaction', 'note', 'setting')
            content (Union[Dict, List]): Actual data payload

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'data', and 'errors' keys
        """
        data_record = ApplicationData(
            user_id=user_id,
            data_type=data_type,
            content=content
        )

        validation_result = data_record.validate()

        if validation_result["valid"]:
            return {
                "success": True,
                "data": data_record,
                "errors": []
            }
        else:
            return {
                "success": False,
                "data": data_record,
                "errors": validation_result["errors"]
            }

    def validate_data_type(self, data_type: str) -> bool:
        """
        Validate if the data type is allowed.

        Args:
            data_type (str): The data type to validate

        Returns:
            bool: True if the data type is valid, False otherwise
        """
        # Define allowed data types
        allowed_types = ['transaction', 'note', 'setting', 'document', 'profile']

        return data_type in allowed_types