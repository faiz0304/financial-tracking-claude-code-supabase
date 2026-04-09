"""
Session Token Model

This module defines the Session Token entity with validation and data handling
for authentication and authorization.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import uuid
from ..lib.validators import Validator


class SessionToken:
    """
    Represents a session token for authentication and authorization.
    """

    def __init__(self, token_id: str = None, user_id: str = None, token_type: str = None,
                 token_hash: str = None, expires_at: str = None, created_at: str = None):
        """
        Initialize a Session Token instance.

        Args:
            token_id (str): Unique identifier for the token (UUID)
            user_id (str): ID of the user who owns this token
            token_type (str): Type of token (access, refresh)
            token_hash (str): Hashed token value
            expires_at (str): ISO format timestamp of token expiration
            created_at (str): ISO format timestamp of creation
        """
        self.id = token_id or str(uuid.uuid4())
        self.user_id = user_id
        self.token_type = token_type.lower() if token_type else None
        self.token_hash = token_hash
        self.expires_at = expires_at
        self.created_at = created_at or datetime.now().isoformat()

    def validate(self) -> Dict[str, Any]:
        """
        Validate the session token data.

        Returns:
            Dict[str, Any]: Dictionary with 'valid' boolean and 'errors' list
        """
        errors = []

        # Validate user_id
        if not self.user_id:
            errors.append("User ID is required")
        elif not Validator.validate_uuid(self.user_id):
            errors.append("Invalid user ID format")

        # Validate token_type
        if not self.token_type:
            errors.append("Token type is required")
        elif self.token_type not in ["access", "refresh"]:
            errors.append("Token type must be 'access' or 'refresh'")

        # Validate token_hash
        if not self.token_hash:
            errors.append("Token hash is required")

        # Validate expires_at
        if not self.expires_at:
            errors.append("Expiration time is required")
        else:
            try:
                # Try to parse the expiration time
                exp_datetime = datetime.fromisoformat(self.expires_at.replace('Z', '+00:00'))
                if exp_datetime < datetime.now():
                    errors.append("Expiration time must be in the future")
            except ValueError:
                errors.append("Invalid expiration time format")

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }

    def is_expired(self) -> bool:
        """
        Check if the token is expired.

        Returns:
            bool: True if token is expired, False otherwise
        """
        try:
            exp_datetime = datetime.fromisoformat(self.expires_at.replace('Z', '+00:00'))
            return exp_datetime < datetime.now()
        except ValueError:
            # If we can't parse the date, consider it expired
            return True

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the session token to a dictionary representation.

        Returns:
            Dict[str, Any]: Dictionary representation of the session token
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "token_type": self.token_type,
            "token_hash": self.token_hash,
            "expires_at": self.expires_at,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SessionToken':
        """
        Create a SessionToken instance from a dictionary.

        Args:
            data (Dict[str, Any]): Dictionary containing session token data

        Returns:
            SessionToken: New SessionToken instance
        """
        return cls(
            token_id=data.get('id'),
            user_id=data.get('user_id'),
            token_type=data.get('token_type'),
            token_hash=data.get('token_hash'),
            expires_at=data.get('expires_at'),
            created_at=data.get('created_at')
        )

    def __str__(self) -> str:
        """
        String representation of the session token.

        Returns:
            str: String representation
        """
        return f"SessionToken(id={self.id}, user_id={self.user_id}, type={self.token_type})"

    def __repr__(self) -> str:
        """
        Detailed string representation of the session token.

        Returns:
            str: Detailed string representation
        """
        return self.__str__()


class SessionTokenManager:
    """
    Manager class for handling session tokens and related operations.
    """

    def __init__(self):
        """
        Initialize the session token manager.
        """
        self.validator = Validator()

    def create_token(self, user_id: str, token_type: str, token_hash: str,
                     expires_in_hours: int = 24) -> Dict[str, Any]:
        """
        Create a new session token with validation.

        Args:
            user_id (str): ID of the user who owns this token
            token_type (str): Type of token (access, refresh)
            token_hash (str): Hashed token value
            expires_in_hours (int): Number of hours until token expires (default 24)

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'token', and 'errors' keys
        """
        # Calculate expiration time
        expires_at = (datetime.now() + timedelta(hours=expires_in_hours)).isoformat()

        token = SessionToken(
            user_id=user_id,
            token_type=token_type,
            token_hash=token_hash,
            expires_at=expires_at
        )

        validation_result = token.validate()

        if validation_result["valid"]:
            return {
                "success": True,
                "token": token,
                "errors": []
            }
        else:
            return {
                "success": False,
                "token": token,
                "errors": validation_result["errors"]
            }

    def validate_token_type(self, token_type: str) -> bool:
        """
        Validate if the token type is allowed.

        Args:
            token_type (str): The token type to validate

        Returns:
            bool: True if the token type is valid, False otherwise
        """
        # Define allowed token types
        allowed_types = ["access", "refresh"]

        return token_type.lower() in allowed_types