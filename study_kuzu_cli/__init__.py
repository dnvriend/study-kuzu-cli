"""Study project for learning KùzuDB embedded graph database.

This package provides CLI tools for exploring and learning KùzuDB,
an embedded Cypher-compatible graph database with Polars integration.

This module provides:
- Version information
- Package-level exports

Key Components:
- cli: Click-based CLI entry point with subcommands
- kuzu_demo: Demo module showing K8s-like graph operations
- repl: Interactive Cypher query shell
- logging_config: Multi-level verbosity logging (-v/-vv/-vvv)
- completion: Shell completion for bash/zsh/fish

Domain Glossary:
- KùzuDB: Embedded graph database supporting Cypher queries
- Cypher: Graph query language (Neo4j compatible)
- Node: Graph vertex (e.g., Service, Pod)
- Relationship: Graph edge connecting nodes (e.g., SELECTS)
- Schema: Node and relationship table definitions

Example:
    >>> from study_kuzu_cli import __version__
    >>> print(__version__)
    '0.1.0'

Note:
    This code was generated with assistance from AI coding tools
    and has been reviewed and tested by a human.
"""

__version__ = "0.1.0"
