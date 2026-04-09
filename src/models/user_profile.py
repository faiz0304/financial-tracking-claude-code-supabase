"""
User Profile Model

This module defines the User Profile entity with validation and data handling.
"""

from typing import Optional, Dict, Any
from datetime import datetime
import uuid
from ..lib.validators import Validator


class UserProfile:
    """
    Represents a user profile in the system with validation and data handling.
    """

    def __init__(self, user_id: str = None, email: str = None, username: str = None,
                 full_name: str = None, avatar_url: str = None, created_at: str = None,
                 updated_at: str = None):
        """
        Initialize a User Profile instance.

        Args:
            user_id (str): Unique identifier for the user (UUID)
            email (str): User's email address
            username (str): User's username (optional)
            full_name (str): User's full name (optional)
            avatar_url (str): URL to user's avatar image (optional)
            created_at (str): ISO format timestamp of creation
            updated_at (str): ISO format timestamp of last update
        """
        self.id = user_id or str(uuid.uuid4())
        self.email = email
        self.username = username
        self.full_name = full_name
        self.avatar_url = avatar_url
        self.created_at = created_at or datetime.now().isoformat()
        self.updated_at = updated_at or datetime.now().isoformat()

    def validate(self) -> Dict[str, Any]:
        """
        Validate the user profile data.

        Returns:
            Dict[str, Any]: Dictionary with 'valid' boolean and 'errors' list
        """
        errors = []

        # Validate email
        if not self.email:
            errors.append("Email is required")
        elif not Validator.validate_email(self.email):
            errors.append("Invalid email format")

        # Validate username if provided
        if self.username:
            if not Validator.validate_username(self.username):
                errors.append("Username must be 3-30 characters, alphanumeric with underscores/hyphens")

        # Validate avatar URL if provided
        if self.avatar_url:
            if not Validator.validate_url(self.avatar_url):
                errors.append("Invalid avatar URL format")

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the user profile to a dictionary representation.

        Returns:
            Dict[str, Any]: Dictionary representation of the user profile
        """
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "full_name": self.full_name,
            "avatar_url": self.avatar_url,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserProfile':
        """
        Create a UserProfile instance from a dictionary.

        Args:
            data (Dict[str, Any]): Dictionary containing user profile data

        Returns:
            UserProfile: New UserProfile instance
        """
        return cls(
            user_id=data.get('id'),
            email=data.get('email'),
            username=data.get('username'),
            full_name=data.get('full_name'),
            avatar_url=data.get('avatar_url'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def update(self, **kwargs) -> bool:
        """
        Update user profile fields with validation.

        Args:
            **kwargs: Fields to update

        Returns:
            bool: True if update was successful, False if validation failed
        """
        # Update fields
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)

        # Update timestamp
        self.updated_at = datetime.now().isoformat()

        # Validate the updated profile
        validation_result = self.validate()
        return validation_result["valid"]

    def __str__(self) -> str:
        """
        String representation of the user profile.

        Returns:
            str: String representation
        """
        return f"UserProfile(id={self.id}, email={self.email}, username={self.username})"

    def __repr__(self) -> str:
        """
        Detailed string representation of the user profile.

        Returns:
            str: Detailed string representation
        """
        return self.__str__()


class UserProfileManager:
    """
    Manager class for handling multiple user profiles and related operations.
    """

    def __init__(self):
        """
        Initialize the user profile manager.
        """
        self.validator = Validator()

    def create_profile(self, email: str, username: str = None, full_name: str = None,
                      avatar_url: str = None) -> Dict[str, Any]:
        """
        Create a new user profile with validation.

        Args:
            email (str): User's email address
            username (str, optional): User's username
            full_name (str, optional): User's full name
            avatar_url (str, optional): URL to user's avatar image

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'profile', and 'errors' keys
        """
        profile = UserProfile(
            email=email,
            username=username,
            full_name=full_name,
            avatar_url=avatar_url
        )

        validation_result = profile.validate()

        if validation_result["valid"]:
            return {
                "success": True,
                "profile": profile,
                "errors": []
            }
        else:
            return {
                "success": False,
                "profile": profile,
                "errors": validation_result["errors"]
            }