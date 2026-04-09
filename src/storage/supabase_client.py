"""
Supabase Client Wrapper

This module provides a wrapper around the Supabase client to handle
database connections, authentication, and common operations.
"""

import os
from typing import Optional
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SupabaseClient:
    """
    A wrapper class for the Supabase client that handles initialization
    and provides common database operations.
    """

    def __init__(self):
        """
        Initialize the Supabase client with credentials from environment variables.
        """
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_ANON_KEY")

        if not self.url or not self.key:
            raise ValueError(
                "Missing Supabase configuration. Please set SUPABASE_URL and SUPABASE_ANON_KEY "
                "environment variables or create a .env file with these values."
            )

        self.client: Optional[Client] = None
        self._connect()

    def _connect(self):
        """
        Create a connection to the Supabase client.
        """
        try:
            self.client = create_client(self.url, self.key)
            print(f"Successfully connected to Supabase at {self.url}")
        except Exception as e:
            print(f"Failed to connect to Supabase: {str(e)}")
            raise

    def get_client(self) -> Client:
        """
        Get the Supabase client instance.

        Returns:
            Client: The Supabase client instance
        """
        if not self.client:
            self._connect()
        return self.client

    def get_table(self, table_name: str):
        """
        Get a reference to a specific table in the database.

        Args:
            table_name (str): The name of the table

        Returns:
            A table reference that can be used for queries
        """
        if not self.client:
            self._connect()
        return self.client.table(table_name)


# Global instance for easy access
supabase_client = SupabaseClient()


def get_supabase_client() -> SupabaseClient:
    """
    Get the global Supabase client instance.

    Returns:
        SupabaseClient: The global Supabase client instance
    """
    return supabase_client