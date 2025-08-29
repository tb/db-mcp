## Sample DB MCP

Setup:

    brew install mcp-toolbox
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Start toolbox MCP server:

    toolbox --ui -p 8000
    open http://localhost:8000/ui/tools

Or run Fast MCP server:

    fastapi run ./fastmcp_server.py

Test client:

    python agent_test.py

## Sample database

The Sakila sample database (sqlite/sakila.db) was initially developed by Mike Hillyer, a former member of the MySQL AB documentation team. It is intended to provide a standard schema that can be used for examples in books, tutorials, articles, samples, and so forth.

Sample queries:
- https://datamastery.gitlab.io/exercises/sakila-queries.html
