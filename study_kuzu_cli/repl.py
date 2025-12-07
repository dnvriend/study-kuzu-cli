"""Interactive REPL for KùzuDB Cypher queries.

Provides an interactive shell for executing Cypher queries against
a KùzuDB database with multi-line support and built-in commands.

This module provides:
- Interactive REPL loop with command prompt
- Query result formatting as tables
- Built-in commands (.help, .schema, .tables, .tree, .clear, .quit)
- Multi-line query support with semicolon termination
- Single query execution for CLI integration

Key Components:
- run_repl: Start interactive REPL session
- run_single_query: Execute single query (for CLI)
- execute_query: Execute query and format result
- format_result: Format QueryResult as table
- show_schema: Display database schema
- show_tree: Display complete graph structure

Dependencies:
- kuzu: Embedded graph database engine
- logging_config: Multi-level verbosity logging

Related Modules:
- cli: Invokes run_repl and run_single_query
- kuzu_demo: Shares database concepts

Example:
    >>> from study_kuzu_cli.repl import run_repl
    >>> run_repl(db_path=Path("./my_db"))

Note:
    This code was generated with assistance from AI coding tools
    and has been reviewed and tested by a human.
"""

import shutil
from pathlib import Path
from typing import Any

import kuzu

from study_kuzu_cli.logging_config import get_logger

logger = get_logger(__name__)

# Default database path
DEFAULT_DB_PATH = Path("./kuzu_db")

# REPL commands
HELP_TEXT = """
KùzuDB REPL - Interactive Cypher Shell

Commands:
  .help          Show this help message
  .schema        Show database schema (tables)
  .tables        List all node and relationship tables
  .tree          Show graph structure (nodes, relationships, data)
  .clear         Clear the screen
  .quit / .exit  Exit the REPL

Cypher Examples:
  CREATE NODE TABLE Pod(name STRING, PRIMARY KEY (name))
  CREATE (p:Pod {name: 'nginx'})
  MATCH (p:Pod) RETURN p.name

Multi-line Input:
  - End query with ; to execute
  - Without ;, query continues on next line
  - Empty line executes buffered query
  - Use \\ at end of line to continue without newline
  - Lines starting with -- are comments
"""


def format_result(result: "kuzu.QueryResult") -> str:
    """Format query result as a table.

    Converts KùzuDB QueryResult into a formatted ASCII table with
    column headers, data rows, and row count footer.

    Args:
        result: KùzuDB query result from conn.execute().

    Returns:
        Formatted string with table representation.
        Returns "(empty result)" if no rows.

    Calls:
        result.get_column_names: Get column headers
        result.has_next: Check for more rows
        result.get_next: Get next row

    Called By:
        execute_query: To format query results

    Example:
        >>> result = conn.execute("MATCH (n) RETURN n.name")
        >>> print(format_result(result))
        n.name
        ------
        nginx
        (1 row)
    """
    if not result.has_next():
        return "(empty result)"

    # Get column names
    columns = result.get_column_names()

    # Collect all rows
    rows: list[list[Any]] = []
    while result.has_next():
        row = result.get_next()
        rows.append(list(row))

    if not rows:
        return "(empty result)"

    # Calculate column widths
    widths = [len(str(col)) for col in columns]
    for row in rows:
        for i, val in enumerate(row):
            widths[i] = max(widths[i], len(str(val)))

    # Build output
    lines = []

    # Header
    header = " | ".join(str(col).ljust(widths[i]) for i, col in enumerate(columns))
    lines.append(header)
    lines.append("-" * len(header))

    # Rows
    for row in rows:
        line = " | ".join(str(val).ljust(widths[i]) for i, val in enumerate(row))
        lines.append(line)

    # Footer
    lines.append(f"\n({len(rows)} row{'s' if len(rows) != 1 else ''})")

    return "\n".join(lines)


def execute_query(conn: kuzu.Connection, query: str) -> str:
    """Execute a Cypher query and return formatted result.

    Handles query execution, error handling, and result formatting.
    Supports both data-returning queries and DDL/DML statements.

    Args:
        conn: KùzuDB connection for executing queries.
        query: Cypher query string (semicolon stripped if present).

    Returns:
        Formatted result string or error message.

    Calls:
        conn.execute: Execute Cypher query
        format_result: Format query results

    Called By:
        run_repl: To execute user queries
        run_single_query: To execute CLI queries

    Example:
        >>> result = execute_query(conn, "MATCH (n) RETURN count(n)")
        >>> print(result)
        count(n)
        --------
        42
        (1 row)
    """
    query = query.strip()
    if not query:
        return ""

    # Remove trailing semicolon if present
    if query.endswith(";"):
        query = query[:-1].strip()

    try:
        result = conn.execute(query)

        # Check if it's a query that returns results
        if isinstance(result, list):
            return "Query executed successfully."

        # Try to format results
        try:
            return format_result(result)
        except Exception:
            return "Query executed successfully."

    except RuntimeError as e:
        return f"Error: {e}"


def show_schema(conn: kuzu.Connection) -> str:
    """Show database schema.

    Lists all node and relationship tables in the database
    using KùzuDB's show_tables() function.

    Args:
        conn: KùzuDB connection for executing queries.

    Returns:
        Schema description string with table names grouped by type.

    Calls:
        conn.execute: Execute show_tables() query

    Called By:
        run_repl: When .schema or .tables command is used

    Example:
        >>> print(show_schema(conn))
        Database Schema
        ========================================
        Node Tables:
          - Service
          - Pod
        Relationship Tables:
          - SELECTS
    """
    lines = ["Database Schema", "=" * 40]

    # Get tables - columns: id, name, type, database name, comment
    try:
        result = conn.execute("CALL show_tables() RETURN *")
        tables: list[tuple[str, str]] = []
        while result.has_next():  # type: ignore[union-attr]
            row = result.get_next()  # type: ignore[union-attr]
            # row[1] = name, row[2] = type (NODE or REL)
            tables.append((str(row[1]), str(row[2])))  # type: ignore[index]

        node_tables = [t for t in tables if t[1] == "NODE"]
        rel_tables = [t for t in tables if t[1] == "REL"]

        if node_tables:
            lines.append("\nNode Tables:")
            for name, _ in node_tables:
                lines.append(f"  - {name}")

        if rel_tables:
            lines.append("\nRelationship Tables:")
            for name, _ in rel_tables:
                lines.append(f"  - {name}")

        if not tables:
            lines.append("\n(no tables defined)")

    except RuntimeError as e:
        lines.append(f"\nError getting schema: {e}")

    return "\n".join(lines)


def show_tree(conn: kuzu.Connection) -> str:
    """Show complete graph structure as a tree.

    Displays all node tables with sample data and relationship
    tables with edge counts and sample edges.

    Args:
        conn: KùzuDB connection for executing queries.

    Returns:
        Tree representation of the graph with sample data.

    Calls:
        conn.execute: Execute multiple introspection queries

    Called By:
        run_repl: When .tree command is used
    """
    lines = ["Graph Tree", "=" * 40]

    try:
        # Get all tables
        result = conn.execute("CALL show_tables() RETURN *")
        tables: list[tuple[int, str, str]] = []
        while result.has_next():  # type: ignore[union-attr]
            row = result.get_next()  # type: ignore[union-attr]
            # row[0] = id, row[1] = name, row[2] = type
            tables.append((int(row[0]), str(row[1]), str(row[2])))  # type: ignore[index]

        node_tables = [t for t in tables if t[2] == "NODE"]
        rel_tables = [t for t in tables if t[2] == "REL"]

        if not tables:
            lines.append("\n(empty graph)")
            return "\n".join(lines)

        # Show node tables with data
        for _, name, _ in node_tables:
            lines.append(f"\n[{name}]")

            # Get node count and sample data
            try:
                count_result = conn.execute(f"MATCH (n:{name}) RETURN count(n)")
                if count_result.has_next():  # type: ignore[union-attr]
                    count = count_result.get_next()[0]  # type: ignore[union-attr,index]
                    lines.append(f"  Count: {count}")

                # Get sample nodes (up to 5)
                sample_result = conn.execute(f"MATCH (n:{name}) RETURN n.* LIMIT 5")
                col_names = sample_result.get_column_names()  # type: ignore[union-attr]
                samples = []
                while sample_result.has_next():  # type: ignore[union-attr]
                    row = sample_result.get_next()  # type: ignore[union-attr]
                    # Format as key=value pairs
                    props = []
                    for i, col in enumerate(col_names):
                        # Remove table prefix from column name
                        col_name = col.split(".")[-1] if "." in col else col
                        props.append(f"{col_name}={row[i]}")  # type: ignore[index]
                    samples.append(", ".join(props))

                if samples:
                    lines.append("  Nodes:")
                    for s in samples:
                        lines.append(f"    - {s}")
            except RuntimeError:
                pass

        # Show relationships
        if rel_tables:
            lines.append("\n[Relationships]")
            for _, name, _ in rel_tables:
                try:
                    # Get relationship count
                    count_result = conn.execute(f"MATCH ()-[r:{name}]->() RETURN count(r)")
                    count = 0
                    if count_result.has_next():  # type: ignore[union-attr]
                        count = count_result.get_next()[0]  # type: ignore[union-attr,index]

                    lines.append(f"  {name}: {count} edges")

                    # Show sample edges - get first column of each node as identifier
                    edge_result = conn.execute(f"MATCH (a)-[r:{name}]->(b) RETURN a.*, b.* LIMIT 3")
                    edge_cols = edge_result.get_column_names()  # type: ignore[union-attr]
                    while edge_result.has_next():  # type: ignore[union-attr]
                        row = edge_result.get_next()  # type: ignore[union-attr]
                        # Find first a.* and first b.* column values
                        a_val = None
                        b_val = None
                        for i, col in enumerate(edge_cols):
                            if col.startswith("a.") and a_val is None:
                                a_val = row[i]  # type: ignore[index]
                            elif col.startswith("b.") and b_val is None:
                                b_val = row[i]  # type: ignore[index]
                        lines.append(f"    {a_val} -> {b_val}")
                except RuntimeError:
                    lines.append(f"  {name}: (error reading)")

    except RuntimeError as e:
        lines.append(f"\nError: {e}")

    return "\n".join(lines)


def clear_screen() -> None:
    """Clear the terminal screen.

    Uses platform-appropriate command (cls for Windows, clear for Unix).

    Calls:
        os.system: Execute shell command

    Called By:
        run_repl: When .clear command is used
    """
    import os

    os.system("cls" if os.name == "nt" else "clear")


def clean_database(db_path: Path) -> None:
    """Remove database file or directory.

    Safely removes the database at the specified path, handling both
    file-based and directory-based storage.

    Args:
        db_path: Path to database to remove.

    Calls:
        shutil.rmtree: Remove directory tree
        Path.unlink: Remove file

    Called By:
        run_repl: When --clean flag is used
    """
    if db_path.exists():
        logger.info("Cleaning existing database at %s", db_path)
        if db_path.is_dir():
            shutil.rmtree(db_path, ignore_errors=True)
        else:
            db_path.unlink()


def run_repl(db_path: Path = DEFAULT_DB_PATH, clean: bool = False) -> None:
    """Run the interactive REPL.

    Starts an interactive session for executing Cypher queries.
    Supports built-in commands and multi-line query input.

    Args:
        db_path: Path to database directory.
        clean: If True, delete existing database first.

    Calls:
        clean_database: Remove existing database if clean=True
        kuzu.Database: Create database instance
        kuzu.Connection: Create connection to database
        execute_query: Execute user queries
        show_schema: Display schema on .schema/.tables
        show_tree: Display graph tree on .tree
        clear_screen: Clear terminal on .clear

    Called By:
        cli.repl_command: When 'study-kuzu-cli repl' is invoked

    Built-in Commands:
        .help: Show help text
        .schema/.tables: Show database schema
        .tree: Show graph structure with data
        .clear: Clear terminal
        .quit/.exit: Exit REPL

    Multi-line Input:
        - Semicolon terminates query
        - Empty line executes buffered query
        - Backslash continues line without newline
        - Lines starting with -- are comments
    """
    if clean:
        clean_database(db_path)

    # Create database and connection
    logger.info("Opening database at %s", db_path)
    db = kuzu.Database(str(db_path))
    conn = kuzu.Connection(db)

    print(f"KùzuDB REPL - Database: {db_path.absolute()}")
    print("Type .help for commands, .quit to exit\n")

    # Simple REPL loop
    query_buffer = ""

    while True:
        try:
            # Show prompt
            prompt = "kuzu> " if not query_buffer else "   -> "
            line = input(prompt)

        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        # Handle REPL commands
        if line.strip().lower() in (".quit", ".exit", "quit", "exit"):
            print("Goodbye!")
            break

        if line.strip().lower() == ".help":
            print(HELP_TEXT)
            continue

        if line.strip().lower() == ".schema":
            print(show_schema(conn))
            continue

        if line.strip().lower() == ".tables":
            print(show_schema(conn))
            continue

        if line.strip().lower() == ".clear":
            clear_screen()
            continue

        if line.strip().lower() == ".tree":
            print(show_tree(conn))
            continue

        # Skip comment-only lines
        if line.strip().startswith("--"):
            continue

        # Remove inline comments (-- to end of line)
        if "--" in line:
            line = line.split("--")[0]

        # Handle line continuation with backslash
        if line.endswith("\\"):
            query_buffer += line[:-1] + " "
            continue

        # Add line to buffer
        if query_buffer:
            query_buffer += "\n" + line
        else:
            query_buffer = line

        # Check if statement looks complete:
        # - Ends with semicolon, OR
        # - Empty line to execute buffer, OR
        # - Single line that has balanced parentheses (simple statement)
        stripped = query_buffer.strip()

        if not stripped:
            query_buffer = ""
            continue

        # Count parentheses to detect incomplete statements
        open_parens = stripped.count("(") - stripped.count(")")

        # Execute if:
        # 1. Ends with semicolon (explicit terminator)
        # 2. Empty line submitted with buffered content
        # 3. Balanced parentheses and no trailing comma/open paren
        ends_with_semi = stripped.endswith(";")
        empty_line_submit = line.strip() == "" and len(query_buffer.strip()) > 0
        looks_complete = (
            open_parens == 0
            and not stripped.endswith(",")
            and not stripped.endswith("(")
            and "\n" not in query_buffer  # Single line
        )

        should_execute = ends_with_semi or empty_line_submit or looks_complete

        if should_execute:
            result = execute_query(conn, query_buffer)
            if result:
                print(result)
            print()
            query_buffer = ""


def run_single_query(db_path: Path, query: str) -> str:
    """Execute a single query and return result.

    Convenience function for executing a single Cypher query
    without starting the full REPL.

    Args:
        db_path: Path to database directory.
        query: Cypher query string to execute.

    Returns:
        Formatted result string or error message.

    Calls:
        kuzu.Database: Create database instance
        kuzu.Connection: Create connection
        execute_query: Execute and format query

    Called By:
        cli.query_command: When 'study-kuzu-cli query' is invoked

    Example:
        >>> result = run_single_query(Path("./db"), "MATCH (n) RETURN n")
        >>> print(result)
    """
    db = kuzu.Database(str(db_path))
    conn = kuzu.Connection(db)
    return execute_query(conn, query)
