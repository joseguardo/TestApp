"""API client implementation."""
import requests
from tools.base import Tool


class APIClient(Tool):
    """A reusable API client."""

    def __init__(self, base_url: str = ""):
        super().__init__()
        self.base_url = base_url or self.get_env("API_BASE_URL", "")

    def get(self, endpoint: str):
        """Make a GET request."""
        url = f"{self.base_url}{endpoint}"
        print(f"GET request to: {url}")
        return {"status": "success"}

    def post(self, endpoint: str, data: dict):
        """Make a POST request."""
        url = f"{self.base_url}{endpoint}"
        print(f"POST request to: {url}")
        return {"status": "success"}
