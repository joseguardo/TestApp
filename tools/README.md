# Tools

Reusable tools and clients.

## Installation

For development:
```bash
make install-dev
```

For production:
```bash
make install
```

## Usage

```python
from tools.database_client import DatabaseClient
from tools.api_client import APIClient

# Use database client
db = DatabaseClient("postgresql://localhost/mydb")
db.connect()
db.query("SELECT * FROM users")

# Use API client
api = APIClient("https://api.example.com")
api.get("/users")
api.post("/users", {"name": "John"})
```

## Testing

```bash
make test
```

## Development

This is the base repository with no dependencies on other repositories.
