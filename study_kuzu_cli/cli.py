"""CLI entry point for study-kuzu-cli.

Provides the main Click command group and subcommands for interacting
with KùzuDB databases.

This module provides:
- Main CLI entry point with verbose logging support
- Demo subcommand for sample K8s-like graph operations
- REPL subcommand for interactive Cypher queries
- Query subcommand for single query execution
- Shell completion subcommand

Key Components:
- main: Click group with --verbose and --version options
- demo_command: Run KùzuDB demo with sample data
- repl_command: Start interactive Cypher shell
- query_command: Execute single Cypher query
- completion_command: Generate shell completion scripts

Dependencies:
- kuzu_demo: Demo implementation with sample data
- repl: Interactive REPL and single query execution
- logging_config: Verbosity-based logging setup
- completion: Shell completion generation

Related Modules:
- kuzu_demo: Called by demo_command
- repl: Called by repl_command and query_command
- completion: Provides completion_command

Example:
    >>> from study_kuzu_cli.cli import main
    >>> # CLI invocation: study-kuzu-cli demo --clean
    >>> # CLI invocation: study-kuzu-cli repl
    >>> # CLI invocation: study-kuzu-cli query "MATCH (n) RETURN n"

Note:
    This code was generated with assistance from AI coding tools
    and has been reviewed and tested by a human.
"""

from pathlib import Path

import click

from study_kuzu_cli.completion import completion_command
from study_kuzu_cli.kuzu_demo import DEFAULT_DB_PATH as DEMO_DB_PATH
from study_kuzu_cli.kuzu_demo import run_demo
from study_kuzu_cli.logging_config import get_logger, setup_logging
from study_kuzu_cli.repl import DEFAULT_DB_PATH, run_repl, run_single_query

logger = get_logger(__name__)


@click.group(invoke_without_command=True)
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Enable verbose output (use -v for INFO, -vv for DEBUG, -vvv for TRACE)",
)
@click.version_option(version="0.1.0")
@click.pass_context
def main(ctx: click.Context, verbose: int) -> None:
    """A study project to learn kuzu.

    KùzuDB is an embedded graph database that supports Cypher queries
    and integrates with Polars/Pandas DataFrames.

    Calls:
        setup_logging: Configure logging based on verbosity
        click.echo: Display help when no subcommand provided

    Called By:
        CLI entry point via pyproject.toml [project.scripts]

    Examples:

    \b
        # Run the demo (creates sample graph)
        study-kuzu-cli demo

    \b
        # Run demo with verbose output
        study-kuzu-cli -v demo

    \b
        # Clean and recreate the database
        study-kuzu-cli demo --clean

    \b
        # Use custom database path
        study-kuzu-cli demo --db-path ./my_graph_db
    """
    # Store verbose in context for subcommands
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose

    # Setup logging based on verbosity count
    setup_logging(verbose)

    # If no subcommand is provided, show help
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@click.command("demo")
@click.option(
    "--db-path",
    type=click.Path(path_type=Path),
    default=DEMO_DB_PATH,
    help="Path to the KùzuDB database directory.",
)
@click.option(
    "--clean",
    is_flag=True,
    default=False,
    help="Delete existing database before running demo.",
)
@click.pass_context
def demo_command(ctx: click.Context, db_path: Path, clean: bool) -> None:
    """Run the KùzuDB demo with sample K8s-like data.

    Creates a graph with Service and Pod nodes, then demonstrates
    various Cypher queries.

    Args:
        ctx: Click context with verbose setting.
        db_path: Path to database directory.
        clean: If True, delete existing database first.

    Calls:
        run_demo: Execute demo with sample data creation and queries

    Called By:
        main: When 'demo' subcommand is invoked

    Examples:

    \b
        # Run basic demo
        study-kuzu-cli demo

    \b
        # Clean database and start fresh
        study-kuzu-cli demo --clean

    \b
        # Use custom database location
        study-kuzu-cli demo --db-path /tmp/kuzu_test
    """
    logger.info("Starting KùzuDB demo")
    logger.debug("Database path: %s, Clean: %s", db_path, clean)

    run_demo(db_path=db_path, clean=clean)

    logger.info("Demo completed successfully")


@click.command("repl")
@click.option(
    "--db-path",
    type=click.Path(path_type=Path),
    default=DEFAULT_DB_PATH,
    help="Path to the KùzuDB database directory.",
)
@click.option(
    "--clean",
    is_flag=True,
    default=False,
    help="Delete existing database before starting REPL.",
)
@click.pass_context
def repl_command(ctx: click.Context, db_path: Path, clean: bool) -> None:
    """Start an interactive Cypher REPL.

    Opens an interactive shell for executing Cypher queries against
    a KùzuDB database. Type .help for available commands.

    Args:
        ctx: Click context with verbose setting.
        db_path: Path to database directory.
        clean: If True, delete existing database first.

    Calls:
        run_repl: Start interactive REPL loop

    Called By:
        main: When 'repl' subcommand is invoked

    Examples:

    \b
        # Start REPL with default database
        study-kuzu-cli repl

    \b
        # Start with clean database
        study-kuzu-cli repl --clean

    \b
        # Use custom database path
        study-kuzu-cli repl --db-path ./my_graph
    """
    logger.info("Starting REPL")
    run_repl(db_path=db_path, clean=clean)


@click.command("query")
@click.argument("cypher_query")
@click.option(
    "--db-path",
    type=click.Path(path_type=Path),
    default=DEFAULT_DB_PATH,
    help="Path to the KùzuDB database directory.",
)
@click.pass_context
def query_command(ctx: click.Context, cypher_query: str, db_path: Path) -> None:
    """Execute a single Cypher query.

    Runs a Cypher query against the database and prints the result.

    Args:
        ctx: Click context with verbose setting.
        cypher_query: Cypher query string to execute.
        db_path: Path to database directory.

    Calls:
        run_single_query: Execute query and format result
        click.echo: Output result to stdout

    Called By:
        main: When 'query' subcommand is invoked

    Examples:

    \b
        # Query all pods
        study-kuzu-cli query "MATCH (p:Pod) RETURN p.name"

    \b
        # Create a node
        study-kuzu-cli query "CREATE (p:Pod {name: 'nginx'})"

    \b
        # Query with custom database
        study-kuzu-cli query "MATCH (n) RETURN n" --db-path ./my_db
    """
    logger.info("Executing query: %s", cypher_query)
    result = run_single_query(db_path=db_path, query=cypher_query)
    click.echo(result)


# Add subcommands
main.add_command(demo_command)
main.add_command(repl_command)
main.add_command(query_command)
main.add_command(completion_command)


if __name__ == "__main__":
    main()
