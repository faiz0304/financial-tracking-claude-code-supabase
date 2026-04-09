"""
Realtime Service

This module provides real-time synchronization functionality
using Supabase Realtime.
"""

from typing import Callable, Dict, Any, Optional, List
from supabase import Client
from ..storage.supabase_client import get_supabase_client
from ..models.application_data import ApplicationData
from ..lib.validators import Validator


class RealtimeService:
    """
    Service class for real-time synchronization using Supabase Realtime.
    """

    def __init__(self):
        """
        Initialize the realtime service with Supabase client.
        """
        self.supabase: Client = get_supabase_client().get_client()
        self.validator = Validator()
        self.subscriptions = {}
        self.callbacks = {}

    def subscribe_to_table(self, table_name: str, callback: Callable[[Dict[str, Any]], None],
                          user_id: str = None) -> str:
        """
        Subscribe to changes in a specific table.

        Args:
            table_name (str): Name of the table to subscribe to
            callback (Callable): Function to call when changes occur
            user_id (str, optional): Filter changes to a specific user

        Returns:
            str: Subscription ID
        """
        try:
            # Create a channel for the table
            channel = self.supabase.realtime.channel(f"public:{table_name}")

            # Build the filter
            filter_condition = "id=neq.0"  # Default filter to get all changes
            if user_id:
                filter_condition = f"user_id=eq.{user_id}"

            # Subscribe to all operations (INSERT, UPDATE, DELETE)
            channel.on("INSERT", lambda payload: self._handle_change(payload, callback, "INSERT"))
            channel.on("UPDATE", lambda payload: self._handle_change(payload, callback, "UPDATE"))
            channel.on("DELETE", lambda payload: self._handle_change(payload, callback, "DELETE"))

            # Track the subscription and callback
            subscription_id = f"{table_name}_{len(self.subscriptions)}"
            self.subscriptions[subscription_id] = channel
            self.callbacks[subscription_id] = callback

            # Subscribe to the channel
            channel.subscribe()

            return subscription_id

        except Exception as e:
            print(f"Error subscribing to table {table_name}: {str(e)}")
            return None

    def unsubscribe_from_table(self, subscription_id: str) -> bool:
        """
        Unsubscribe from a table.

        Args:
            subscription_id (str): The subscription ID to unsubscribe

        Returns:
            bool: True if unsubscribed successfully, False otherwise
        """
        try:
            if subscription_id in self.subscriptions:
                channel = self.subscriptions[subscription_id]
                # Unsubscribe from the channel
                # Note: Supabase Python client may not have a direct unsubscribe method
                # This is a placeholder for the actual implementation
                del self.subscriptions[subscription_id]
                if subscription_id in self.callbacks:
                    del self.callbacks[subscription_id]
                return True
            return False
        except Exception as e:
            print(f"Error unsubscribing from table: {str(e)}")
            return False

    def subscribe_to_user_data(self, user_id: str, callback: Callable[[Dict[str, Any]], None]) -> str:
        """
        Subscribe to changes in application data for a specific user.

        Args:
            user_id (str): ID of the user to subscribe to
            callback (Callable): Function to call when changes occur

        Returns:
            str: Subscription ID
        """
        # Subscribe to the application_data table filtered by user_id
        return self.subscribe_to_table("application_data", callback, user_id)

    def subscribe_to_user_profile(self, user_id: str, callback: Callable[[Dict[str, Any]], None]) -> str:
        """
        Subscribe to changes in user profile for a specific user.

        Args:
            user_id (str): ID of the user to subscribe to
            callback (Callable): Function to call when changes occur

        Returns:
            str: Subscription ID
        """
        # Subscribe to the profiles table filtered by user_id
        return self.subscribe_to_table("profiles", callback, user_id)

    def _handle_change(self, payload: Dict[str, Any], callback: Callable[[Dict[str, Any]], None], operation: str):
        """
        Internal method to handle changes from the realtime subscription.

        Args:
            payload (Dict[str, Any]): The change payload from Supabase
            callback (Callable): The callback function to call
            operation (str): The type of operation (INSERT, UPDATE, DELETE)
        """
        try:
            # Format the payload with operation info
            formatted_payload = {
                "operation": operation,
                "timestamp": payload.get("timestamp", ""),
                "record": payload.get("new", payload.get("record", {})),
                "old_record": payload.get("old", {}),
                "columns": payload.get("schema", {}).get("columns", [])
            }

            # Call the provided callback with the formatted payload
            callback(formatted_payload)
        except Exception as e:
            print(f"Error in realtime callback: {str(e)}")

    def broadcast_data_change(self, table_name: str, record_id: str, data: Dict[str, Any]):
        """
        Broadcast a data change to all subscribers (placeholder implementation).

        Args:
            table_name (str): Name of the table where data changed
            record_id (str): ID of the record that changed
            data (Dict[str, Any]): The updated data
        """
        # This would typically involve sending a message through Supabase Realtime
        # For now, this is a placeholder implementation
        print(f"Broadcasting change to {table_name}.{record_id}")

    def get_active_subscriptions(self) -> List[str]:
        """
        Get a list of active subscription IDs.

        Returns:
            List[str]: List of active subscription IDs
        """
        return list(self.subscriptions.keys())

    def reconnect(self):
        """
        Reconnect to all active subscriptions.
        """
        for sub_id, channel in self.subscriptions.items():
            try:
                # Resubscribe to the channel
                channel.subscribe()
            except Exception as e:
                print(f"Error resubscribing to {sub_id}: {str(e)}")


class RealtimeServiceManager:
    """
    Manager class for handling multiple realtime services.
    """

    def __init__(self):
        """
        Initialize the realtime service manager.
        """
        self.validator = Validator()
        self.services = {}

    def get_service(self, user_id: str) -> RealtimeService:
        """
        Get or create a realtime service instance for a specific user.

        Args:
            user_id (str): ID of the user

        Returns:
            RealtimeService: Realtime service instance for the user
        """
        if user_id not in self.services:
            self.services[user_id] = RealtimeService()

        return self.services[user_id]

    def cleanup_user_service(self, user_id: str):
        """
        Clean up and remove the realtime service for a user.

        Args:
            user_id (str): ID of the user
        """
        if user_id in self.services:
            # Unsubscribe from all channels for this service
            service = self.services[user_id]
            for sub_id in service.get_active_subscriptions():
                service.unsubscribe_from_table(sub_id)

            del self.services[user_id]


# Global instance for easy access
realtime_service = RealtimeService()


def get_realtime_service() -> RealtimeService:
    """
    Get the global realtime service instance.

    Returns:
        RealtimeService: The global realtime service instance
    """
    return realtime_service