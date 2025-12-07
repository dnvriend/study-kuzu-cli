"""CLI entry point for study-kuzu-cli.

Note: This code was generated with assistance from AI coding tools
and has been reviewed and tested by a human.
"""

import click

from study_kuzu_cli.completion import completion_command
from study_kuzu_cli.logging_config import get_logger, setup_logging
from study_kuzu_cli.utils import get_greeting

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
    """A study project to learn kuzu"""
    # Setup logging based on verbosity count
    setup_logging(verbose)

    # If no subcommand is provided, run the default behavior
    if ctx.invoked_subcommand is None:
        logger.info("study-kuzu-cli started")
        logger.debug("Running with verbose level: %d", verbose)

        greeting = get_greeting()
        click.echo(greeting)

        logger.info("study-kuzu-cli completed")


# Add completion subcommand
main.add_command(completion_command)


if __name__ == "__main__":
    main()
