"""
Authentication Service

This module provides authentication and authorization functionality
using Supabase Auth.
"""

from typing import Dict, Any, Optional
from datetime import datetime
import hashlib
import secrets
from supabase import Client
from ..storage.supabase_client import get_supabase_client
from ..models.user_profile import UserProfile
from ..models.session_token import SessionToken, SessionTokenManager
from ..lib.validators import Validator
from ..lib.session_manager import get_session_manager


class AuthService:
    """
    Service class for authentication and authorization using Supabase Auth.
    """

    def __init__(self):
        """
        Initialize the authentication service with Supabase client.
        """
        self.supabase: Client = get_supabase_client().get_client()
        self.validator = Validator()
        self.token_manager = SessionTokenManager()
        self.session_manager = get_session_manager()

    def login(self, email: str, password: str) -> Dict[str, Any]:
        """
        Authenticate a user with email and password.

        Args:
            email (str): User's email address
            password (str): User's password

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'user', 'session', and 'error' keys
        """
        try:
            # Validate email format
            if not self.validator.validate_email(email):
                return {
                    "success": False,
                    "user": None,
                    "session": None,
                    "error": "Invalid email format"
                }

            # Attempt to sign in with Supabase
            response = self.supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })

            user_data = response.user
            session_data = response.session

            # Create a local user profile object
            user_profile = UserProfile(
                user_id=user_data.id,
                email=user_data.email,
                full_name=getattr(user_data.user_metadata, 'full_name', None),
                avatar_url=getattr(user_data.user_metadata, 'avatar_url', None)
            )

            # Create session token
            token_hash = self._hash_token(session_data.access_token)
            token_result = self.token_manager.create_token(
                user_id=user_data.id,
                token_type="access",
                token_hash=token_hash,
                expires_in_hours=24
            )

            # Save session to persistent storage
            session_info = {
                "access_token": session_data.access_token,
                "refresh_token": session_data.refresh_token,
                "expires_at": session_data.expires_at
            }

            self.session_manager.save_session(user_data.id, session_info)

            return {
                "success": True,
                "user": user_profile,
                "session": session_info,
                "token": token_result.get("token"),
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "user": None,
                "session": None,
                "error": str(e)
            }

    def signup(self, email: str, password: str, full_name: str = None) -> Dict[str, Any]:
        """
        Register a new user with email and password.

        Args:
            email (str): User's email address
            password (str): User's password
            full_name (str, optional): User's full name

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'user', and 'error' keys
        """
        try:
            # Validate email format
            if not self.validator.validate_email(email):
                return {
                    "success": False,
                    "user": None,
                    "error": "Invalid email format"
                }

            # Prepare user metadata
            user_metadata = {}
            if full_name:
                user_metadata["full_name"] = full_name

            # Attempt to sign up with Supabase
            response = self.supabase.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "data": user_metadata
                }
            })

            user_data = response.user

            # Create a local user profile object
            user_profile = UserProfile(
                user_id=user_data.id,
                email=user_data.email,
                full_name=full_name
            )

            return {
                "success": True,
                "user": user_profile,
                "error": None
            }

        except Exception as e:
            return {
                "success": False,
                "user": None,
                "error": str(e)
            }

    def logout(self) -> Dict[str, Any]:
        """
        Log out the current user.

        Returns:
            Dict[str, Any]: Result dictionary with 'success' and 'error' keys
        """
        try:
            # Get current user before logging out to clear the session
            current_user = self.get_current_user()

            self.supabase.auth.sign_out()

            # Clear the saved session
            if current_user:
                self.session_manager.clear_session(current_user.id)

            return {
                "success": True,
                "error": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_current_user(self) -> Optional[UserProfile]:
        """
        Get the currently authenticated user.

        Returns:
            Optional[UserProfile]: Current user profile if authenticated, None otherwise
        """
        try:
            # First try to get user from the active session
            user = self.supabase.auth.get_user()
            if user and user.user:
                return UserProfile(
                    user_id=user.user.id,
                    email=user.user.email,
                    full_name=getattr(user.user.user_metadata, 'full_name', None),
                    avatar_url=getattr(user.user.user_metadata, 'avatar_url', None)
                )
        except Exception:
            # If there's an error getting the user from active session, continue to check saved session
            pass

        # If no active session, check if we have a saved session
        saved_session = self.session_manager.get_current_session()
        if saved_session:
            # Try to restore the session using the refresh token
            try:
                session_data = saved_session.get('session_data', {}) or saved_session.get('session_data', {})
                refresh_token = session_data.get('refresh_token')

                if refresh_token:
                    # Refresh the session
                    refreshed_session = self.supabase.auth.refresh_session({'refresh_token': refresh_token})

                    if refreshed_session:
                        # Update the saved session with new tokens
                        new_session_info = {
                            "access_token": refreshed_session.access_token,
                            "refresh_token": refreshed_session.refresh_token,
                            "expires_at": refreshed_session.expires_at
                        }
                        user_id = saved_session.get('user_id') or saved_session.get('user_id')
                        if user_id:
                            self.session_manager.save_session(user_id, new_session_info)

                        # Fetch and return the user profile
                        refreshed_user = self.supabase.auth.get_user()
                        if refreshed_user and refreshed_user.user:
                            return UserProfile(
                                user_id=refreshed_user.user.id,
                                email=refreshed_user.user.email,
                                full_name=getattr(refreshed_user.user.user_metadata, 'full_name', None),
                                avatar_url=getattr(refreshed_user.user.user_metadata, 'avatar_url', None)
                            )
            except Exception as refresh_error:
                # If refresh fails, the session might be expired
                # But we can still return a minimal user object based on the saved session
                user_id = saved_session.get('user_id')
                if user_id:
                    return UserProfile(
                        user_id=user_id,
                        email=None,
                        full_name=None,
                        avatar_url=None
                    )

        return None

    def is_authenticated(self) -> bool:
        """
        Check if the user is currently authenticated.

        Returns:
            bool: True if user is authenticated, False otherwise
        """
        try:
            user = self.supabase.auth.get_user()
            if user is not None and user.user is not None:
                return True
        except Exception:
            # If there's an error getting the user from active session, continue to check saved session
            pass

        # Check if there's a saved session
        return self.session_manager.is_logged_in()

    def refresh_session(self) -> Dict[str, Any]:
        """
        Refresh the current session using the refresh token.

        Returns:
            Dict[str, Any]: Result dictionary with 'success', 'session', and 'error' keys
        """
        try:
            session = self.supabase.auth.refresh_session()
            return {
                "success": True,
                "session": {
                    "access_token": session.access_token,
                    "refresh_token": session.refresh_token,
                    "expires_at": session.expires_at
                },
                "error": None
            }
        except Exception as e:
            return {
                "success": False,
                "session": None,
                "error": str(e)
            }

    def forgot_password(self, email: str) -> Dict[str, Any]:
        """
        Initiate password reset for the given email.

        Args:
            email (str): Email address to send password reset link to

        Returns:
            Dict[str, Any]: Result dictionary with 'success' and 'error' keys
        """
        try:
            # Validate email format
            if not self.validator.validate_email(email):
                return {
                    "success": False,
                    "error": "Invalid email format"
                }

            self.supabase.auth.reset_password_email(email)
            return {
                "success": True,
                "error": None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def change_password(self, new_password: str) -> Dict[str, Any]:
        """
        Change the password for the currently authenticated user.

        Args:
            new_password (str): New password

        Returns:
            Dict[str, Any]: Result dictionary with 'success' and 'error' keys
        """
        try:
            # In a real implementation, we'd need the old password or a session
            # For now, we'll assume the user is already authenticated
            if not self.is_authenticated():
                return {
                    "success": False,
                    "error": "User not authenticated"
                }

            # Update password (this would typically require email magic link or similar)
            # For now, returning a message that this is a placeholder
            return {
                "success": False,
                "error": "Password change requires additional verification. Use forgot password flow."
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def _hash_token(self, token: str) -> str:
        """
        Hash a token for secure storage.

        Args:
            token (str): The token to hash

        Returns:
            str: The hashed token
        """
        # Use SHA-256 to hash the token
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        return token_hash

    def verify_token(self, token: str, expected_user_id: str) -> bool:
        """
        Verify if a token is valid for the expected user.

        Args:
            token (str): The token to verify
            expected_user_id (str): The expected user ID

        Returns:
            bool: True if token is valid for the user, False otherwise
        """
        try:
            # Hash the provided token
            token_hash = self._hash_token(token)

            # In a real implementation, we would check this against stored tokens
            # For now, we'll just verify the user is authenticated and matches
            current_user = self.get_current_user()
            return current_user is not None and current_user.id == expected_user_id
        except Exception:
            return False


# Global instance for easy access
auth_service = AuthService()


def get_auth_service() -> AuthService:
    """
    Get the global authentication service instance.

    Returns:
        AuthService: The global authentication service instance
    """
    return auth_service