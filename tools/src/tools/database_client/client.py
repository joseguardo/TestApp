"""Database client implementation."""
from tools.base import Tool


class DatabaseClient(Tool):
    """A reusable database client."""

    def __init__(self, connection_string: str = ""):
        super().__init__()
        self.connection_string = connection_string or self.get_env("DATABASE_CONNECTION_STRING", "")

    def connect(self):
        """Connect to the database."""
        print(f"Connecting to database: {self.connection_string}")

    def query(self, sql: str):
        """Execute a query."""
        print(f"Executing query: {sql}")
        return []
