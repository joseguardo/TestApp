# Tools Repository - Claude Development Guide

## Overview
This is the **tools** repository - the base dependency with no internal dependencies.

## Structure
```
tools/
├── src/tools/
│   ├── base.py            # Base Tool class (parent for all tools)
│   ├── database_client/   # Database client utilities
│   └── api_client/        # API client utilities
```

## Architecture

### Base Tool Class
All tools in this repository **MUST** inherit from the `Tool` base class located in `src/tools/base.py`.

**Key Requirements:**
- **Inheritance**: All new tools must inherit from `Tool`
- **Super initialization**: Call `super().__init__()` in child class constructors
- **Environment variables**: The Tool class automatically loads `.env` files on initialization

**Example:**
```python
from tools.base import Tool

class MyNewTool(Tool):
    def __init__(self, config: str = ""):
        super().__init__()
        self.config = config or self.get_env("MY_TOOL_CONFIG", "default")
```

**Available Methods:**
- `setup()` - Loads environment variables (called automatically)
- `get_env(key, default)` - Safely retrieve environment variables
- `require_env(key)` - Get required environment variables (raises error if missing)

## Development

### Installing
```bash
make install-dev
```

### Testing
```bash
make test
```

### Making Changes
1. Edit code in `src/tools/`
2. Run tests
3. Commit and push to development branch
4. Other repositories will pull changes via `make tools`

## Dependencies
- No dependencies on other internal repositories
- External: requests, python-dotenv

## Used By
- databases
- agents
