import sqlite3
from typing import List, Optional
from mcp.server.fastmcp import FastMCP

# Initialize MCP server
mcp = FastMCP("Sakila DB MCP Server")

# Connect to the database
conn = sqlite3.connect('data/sakila.db')  # Adjust path if needed
conn.row_factory = sqlite3.Row  # For dict-like results

@mcp.tool()
def get_films_names() -> List[dict]:
    """Retrieves a list of all films with basic details."""
    cursor = conn.cursor()
    cursor.execute("SELECT film_id, title, release_year, length, rating FROM film;")
    return [dict(row) for row in cursor.fetchall()]

@mcp.tool()
def get_actors() -> List[dict]:
    """Retrieves a list of all actors."""
    cursor = conn.cursor()
    cursor.execute("SELECT actor_id, first_name, last_name FROM actor;")
    return [dict(row) for row in cursor.fetchall()]

@mcp.tool()
def get_actors_by_name(first_name: Optional[str] = None, last_name: Optional[str] = None) -> List[dict]:
    """Retrieves a list of actors filtered by first name and/or last name."""
    cursor = conn.cursor()
    query = "SELECT actor_id, first_name, last_name FROM actor WHERE (? IS NULL OR first_name = ?) AND (? IS NULL OR last_name = ?);"
    cursor.execute(query, (first_name, first_name, last_name, last_name))
    return [dict(row) for row in cursor.fetchall()]

@mcp.tool()
def check_film_availability(film_title: str, store_id: int) -> str:
    """Checks if a specific film is available for rent at a given store."""
    cursor = conn.cursor()
    query = """
        SELECT CASE WHEN COUNT(*) > 0 THEN 'Yes' ELSE 'No' END AS available 
        FROM inventory i 
        WHERE i.film_id = (SELECT film_id FROM film WHERE title = ?) 
        AND i.store_id = ? 
        AND i.inventory_id NOT IN (SELECT inventory_id FROM rental WHERE return_date IS NULL);
    """
    cursor.execute(query, (film_title, store_id))
    return cursor.fetchone()['available']

@mcp.tool()
def get_film_due_date(film_title: str) -> str:
    """Calculates the due date for the most recent rental of a specific film."""
    cursor = conn.cursor()
    query = """
        SELECT DATE(r.rental_date, '+' || f.rental_duration || ' DAY') AS due_date 
        FROM rental r 
        JOIN inventory i ON r.inventory_id = i.inventory_id 
        JOIN film f ON i.film_id = f.film_id 
        WHERE f.title = ? 
        ORDER BY r.rental_date DESC 
        LIMIT 1;
    """
    cursor.execute(query, (film_title,))
    result = cursor.fetchone()
    return result['due_date'] if result else "No recent rental"

@mcp.tool()
def get_average_running_time_by_category() -> List[dict]:
    """Returns the average running time of films grouped by category."""
    cursor = conn.cursor()
    query = """
        SELECT c.name AS category, AVG(f.length) AS average_length 
        FROM category c 
        JOIN film_category fc ON c.category_id = fc.category_id 
        JOIN film f ON fc.film_id = f.film_id 
        GROUP BY c.name;
    """
    cursor.execute(query)
    return [dict(row) for row in cursor.fetchall()]

@mcp.tool()
def list_sql_tables() -> List[str]:
    """Lists all tables in the database."""
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table';")
    return [row['name'] for row in cursor.fetchall()]

@mcp.tool()
def get_sql_table_schema(table_name: str) -> List[dict]:
    """Retrieves the schema (column names and types) for a specific table."""
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(?);", (table_name,))
    return [dict(row) for row in cursor.fetchall()]

@mcp.tool()
def execute_custom_sql_query(sql_query: str) -> List[dict]:
    """Executes a custom SELECT SQL query on the database. Useful for debugging or explaining why a query returns an empty set. Only SELECT statements are allowed."""
    if not sql_query.lower().startswith('select'):
        raise ValueError("Only SELECT statements are allowed.")
    cursor = conn.cursor()
    cursor.execute(sql_query)
    return [dict(row) for row in cursor.fetchall()]

if __name__ == "__main__":
    mcp.run()