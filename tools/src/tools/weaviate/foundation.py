"""Weaviate Foundation - Connection and client lifecycle management."""
import weaviate
from weaviate.classes.init import Auth
from typing import Optional
from contextlib import contextmanager

from ..base import Tool


class WeaviateFoundation(Tool):
    """
    Foundation class for Weaviate operations.

    Manages client connections, authentication, and lifecycle.
    All Weaviate tool classes inherit from this foundation.

    Environment Variables:
        WEAVIATE_URL: Weaviate cluster URL (required)
        WEAVIATE_API_KEY: API key for authentication (optional, for cloud)
        WEAVIATE_USERNAME: Username for password auth (optional)
        WEAVIATE_PASSWORD: Password for password auth (optional)
    """

    def __init__(self):
        """Initialize the foundation and set up environment."""
        super().__init__()
        self._client: Optional[weaviate.WeaviateClient] = None
        self._is_connected = False

    def connect(self) -> weaviate.WeaviateClient:
        """
        Establish connection to Weaviate instance.

        Returns:
            Connected Weaviate client

        Raises:
            ValueError: If required environment variables are missing
            ConnectionError: If connection fails
        """
        if self._is_connected and self._client is not None:
            return self._client

        weaviate_url = self.require_env("WEAVIATE_URL")

        # Determine authentication method
        api_key = self.get_env("WEAVIATE_API_KEY")
        username = self.get_env("WEAVIATE_USERNAME")
        password = self.get_env("WEAVIATE_PASSWORD")

        try:
            if api_key:
                # API key authentication (Weaviate Cloud)
                self._client = weaviate.connect_to_weaviate_cloud(
                    cluster_url=weaviate_url,
                    auth_credentials=Auth.api_key(api_key)
                )
            elif username and password:
                # Username/password authentication
                self._client = weaviate.connect_to_weaviate_cloud(
                    cluster_url=weaviate_url,
                    auth_credentials=Auth.client_password(
                        username=username,
                        password=password
                    )
                )
            else:
                # No authentication (local instance)
                self._client = weaviate.connect_to_local(host=weaviate_url)

            self._is_connected = True
            return self._client

        except Exception as e:
            raise ConnectionError(f"Failed to connect to Weaviate: {str(e)}")

    def disconnect(self) -> None:
        """
        Close the connection to Weaviate instance.

        Safely closes the client connection and resets state.
        """
        if self._client is not None:
            try:
                self._client.close()
            except Exception:
                pass  # Ignore errors during cleanup
            finally:
                self._client = None
                self._is_connected = False

    def get_client(self) -> weaviate.WeaviateClient:
        """
        Get the active Weaviate client.

        Returns:
            Active Weaviate client

        Raises:
            ConnectionError: If not connected
        """
        if not self._is_connected or self._client is None:
            raise ConnectionError("Not connected to Weaviate. Call connect() first.")
        return self._client

    def is_connected(self) -> bool:
        """
        Check if currently connected to Weaviate.

        Returns:
            True if connected, False otherwise
        """
        return self._is_connected and self._client is not None

    def validate_connection(self) -> bool:
        """
        Validate the connection by checking if the client is ready.

        Returns:
            True if connection is valid and ready, False otherwise
        """
        if not self.is_connected():
            return False

        try:
            # Simple check to verify connection is alive
            self._client.is_ready()
            return True
        except Exception:
            return False

    @contextmanager
    def connection_context(self):
        """
        Context manager for automatic connection lifecycle.

        Usage:
            with foundation.connection_context():
                # Use client here
                client = foundation.get_client()

        Yields:
            WeaviateClient instance
        """
        try:
            client = self.connect()
            yield client
        finally:
            self.disconnect()

    def __enter__(self):
        """Enable use as context manager."""
        return self.connect()

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Clean up when exiting context."""
        self.disconnect()
        return False
