"""Base tool class for all tools."""
import os
from abc import ABC
from typing import Optional
from dotenv import load_dotenv


class Tool(ABC):
    """
    Base class for all tools providing environment variable management.

    This class handles environment variable injection following best practices.
    Child classes inherit the setup() method and environment variable helpers.
    """

    def __init__(self):
        """Initialize the tool."""
        self._is_setup = False
        self.setup()

    def setup(self) -> None:
        """
        Load environment variables from .env file.

        This method is automatically called during initialization.
        Uses python-dotenv to load variables without overriding existing ones.
        """
        if self._is_setup:
            return

        load_dotenv(override=False)
        self._is_setup = True

    def get_env(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Get an environment variable value.

        Args:
            key: Environment variable name
            default: Default value if not found

        Returns:
            The environment variable value or default
        """
        return os.getenv(key, default)

    def require_env(self, key: str) -> str:
        """
        Get a required environment variable.

        Args:
            key: Environment variable name

        Returns:
            The environment variable value

        Raises:
            ValueError: If the environment variable is not set
        """
        value = os.getenv(key)
        if value is None:
            raise ValueError(f"Required environment variable '{key}' is not set")
        return value
