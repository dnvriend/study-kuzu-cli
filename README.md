# study-kuzu-cli

[![Python](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A CLI tool for learning [KùzuDB](https://kuzudb.com/), an embedded Cypher-compatible graph database.

## Features

- Embedded graph database (no server setup required)
- Cypher query language (Neo4j compatible)
- Polars DataFrame integration with zero-copy transfer
- Persistent file-based storage
- Multi-level verbosity logging (-v, -vv, -vvv)
- Shell completion (bash, zsh, fish)

## Installation

Requires Python 3.13+ and [uv](https://github.com/astral-sh/uv).

```bash
git clone https://github.com/dnvriend/study-kuzu-cli.git
cd study-kuzu-cli
uv tool install .
```

## Usage

```bash
# Run demo with sample K8s-like graph (Services -> Pods)
study-kuzu-cli demo

# Clean and recreate database
study-kuzu-cli demo --clean

# Custom database path
study-kuzu-cli demo --db-path ./my_graph_db

# Verbose output
study-kuzu-cli -v demo
```

### Output

```
=== All Services ===
  frontend-svc (namespace: default)
  backend-svc (namespace: default)
  database-svc (namespace: data)

=== Pods for frontend-svc ===
  frontend-pod-1 (namespace: default)
  frontend-pod-2 (namespace: default)

=== Service -> Pod Graph ===
  frontend-svc -> frontend-pod-1
  frontend-svc -> frontend-pod-2

Database stored at: /path/to/kuzu_demo_db
```

## Options

| Option | Description |
|--------|-------------|
| `-v, --verbose` | Increase verbosity (use -v, -vv, -vvv) |
| `-h, --help` | Show help message |
| `--version` | Show version |

### Demo Command

| Option | Description |
|--------|-------------|
| `--db-path PATH` | Database directory (default: ./kuzu_demo_db) |
| `--clean` | Delete existing database before running |

## Graph Schema

```
┌─────────────┐         ┌─────────────┐
│   Service   │─SELECTS─▶│    Pod      │
├─────────────┤         ├─────────────┤
│ name (PK)   │         │ name (PK)   │
│ namespace   │         │ namespace   │
└─────────────┘         └─────────────┘
```

### Cypher Examples

```cypher
-- Find all services
MATCH (s:Service) RETURN s.name, s.namespace

-- Find pods selected by a service
MATCH (s:Service {name: 'frontend-svc'})-[:SELECTS]->(p:Pod)
RETURN p.name, p.namespace

-- Find all service-to-pod relationships
MATCH (s:Service)-[:SELECTS]->(p:Pod)
RETURN s.name, p.name ORDER BY s.name, p.name
```

## Development

```bash
make install    # Install dependencies
make test       # Run tests
make lint       # Run linting
make typecheck  # Run type checking
make pipeline   # Run full CI pipeline
```

## License

[MIT](LICENSE)

## Author

[Dennis Vriend](https://github.com/dnvriend)
