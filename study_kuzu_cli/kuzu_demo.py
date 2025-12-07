"""KùzuDB demo module showing basic graph operations.

Demonstrates core KùzuDB functionality with a Kubernetes-like data model
consisting of Service and Pod nodes connected by SELECTS relationships.

This module provides:
- Database creation and connection management
- Schema definition for node and relationship tables
- Data insertion via Cypher queries
- Data insertion via Polars DataFrames (zero-copy)
- Graph traversal queries

Key Components:
- create_database: Open or create KùzuDB database
- create_schema: Define Service, Pod, and SELECTS tables
- insert_sample_data_cypher: Insert data using Cypher
- insert_sample_data_polars: Insert data using Polars DataFrames
- create_relationships: Create Service-to-Pod relationships
- query_all_services: Query all Service nodes
- query_pods_by_service: Query Pods selected by a Service
- query_service_pod_graph: Query complete Service-Pod graph
- run_demo: Execute complete demo workflow

Dependencies:
- kuzu: Embedded graph database engine
- polars: High-performance DataFrame library
- logging_config: Multi-level verbosity logging

Related Modules:
- cli: Invokes run_demo via demo_command
- repl: Shares database concepts and query patterns

Example:
    >>> from study_kuzu_cli.kuzu_demo import run_demo
    >>> run_demo(db_path=Path("./my_db"), clean=True)

Note:
    This code was generated with assistance from AI coding tools
    and has been reviewed and tested by a human.
"""

import shutil
from pathlib import Path

import kuzu
import polars as pl

from study_kuzu_cli.logging_config import get_logger

logger = get_logger(__name__)

# Default database path
DEFAULT_DB_PATH = Path("./kuzu_demo_db")


def create_database(db_path: Path = DEFAULT_DB_PATH) -> kuzu.Database:
    """Create or open a KùzuDB database.

    Opens an existing database or creates a new one at the specified path.
    KùzuDB uses file-based storage similar to SQLite.

    Args:
        db_path: Path to the database directory.
            - If exists: opens existing database
            - If not exists: creates new database

    Returns:
        KùzuDB Database instance for creating connections.

    Calls:
        kuzu.Database: KùzuDB database constructor

    Called By:
        run_demo: To initialize database for demo
        tests: To create test database instances

    Example:
        >>> db = create_database(Path("./my_graph"))
        >>> conn = kuzu.Connection(db)
    """
    logger.info("Opening database at %s", db_path)
    return kuzu.Database(str(db_path))


def create_schema(conn: kuzu.Connection) -> None:
    """Create the graph schema for K8s-like resources.

    Defines node tables (Service, Pod) and relationship table (SELECTS).
    Tables are created idempotently - existing tables are skipped.

    Args:
        conn: KùzuDB connection for executing DDL statements.

    Raises:
        RuntimeError: If table creation fails for non-existence reasons.

    Calls:
        conn.execute: Execute Cypher DDL statements

    Called By:
        run_demo: To set up schema before inserting data
        tests: To prepare test database schema

    Schema:
        Service(name STRING PRIMARY KEY, namespace STRING)
        Pod(name STRING PRIMARY KEY, namespace STRING)
        SELECTS(FROM Service TO Pod)
    """
    logger.info("Creating schema...")

    # Create node tables
    try:
        conn.execute("CREATE NODE TABLE Service(name STRING, namespace STRING, PRIMARY KEY (name))")
        logger.debug("Created Service node table")
    except RuntimeError as e:
        if "already exists" in str(e).lower():
            logger.debug("Service table already exists")
        else:
            raise

    try:
        conn.execute("CREATE NODE TABLE Pod(name STRING, namespace STRING, PRIMARY KEY (name))")
        logger.debug("Created Pod node table")
    except RuntimeError as e:
        if "already exists" in str(e).lower():
            logger.debug("Pod table already exists")
        else:
            raise

    # Create relationship table
    try:
        conn.execute("CREATE REL TABLE SELECTS(FROM Service TO Pod)")
        logger.debug("Created SELECTS relationship table")
    except RuntimeError as e:
        if "already exists" in str(e).lower():
            logger.debug("SELECTS relationship already exists")
        else:
            raise

    logger.info("Schema created successfully")


def insert_sample_data_cypher(conn: kuzu.Connection) -> None:
    """Insert sample data using Cypher queries.

    Creates sample Service and Pod nodes demonstrating Cypher INSERT syntax.
    Nodes with duplicate primary keys are skipped.

    Args:
        conn: KùzuDB connection for executing queries.

    Calls:
        conn.execute: Execute Cypher CREATE statements

    Called By:
        run_demo: To populate demo data
        tests: To set up test data
    """
    logger.info("Inserting sample data via Cypher...")

    # Insert services
    services = [
        ("frontend-svc", "default"),
        ("backend-svc", "default"),
        ("database-svc", "data"),
    ]

    for name, namespace in services:
        try:
            conn.execute(f"CREATE (s:Service {{name: '{name}', namespace: '{namespace}'}})")
            logger.debug("Inserted service: %s", name)
        except RuntimeError as e:
            if "primary key" in str(e).lower() or "duplicate" in str(e).lower():
                logger.debug("Service %s already exists", name)
            else:
                raise

    # Insert pods
    pods = [
        ("frontend-pod-1", "default"),
        ("frontend-pod-2", "default"),
        ("backend-pod-1", "default"),
        ("db-pod-1", "data"),
    ]

    for name, namespace in pods:
        try:
            conn.execute(f"CREATE (p:Pod {{name: '{name}', namespace: '{namespace}'}})")
            logger.debug("Inserted pod: %s", name)
        except RuntimeError as e:
            if "primary key" in str(e).lower() or "duplicate" in str(e).lower():
                logger.debug("Pod %s already exists", name)
            else:
                raise

    logger.info("Sample data inserted")


def insert_sample_data_polars(conn: kuzu.Connection) -> None:
    """Insert sample data using Polars DataFrames.

    Demonstrates KùzuDB's zero-copy DataFrame integration for bulk loading.
    Uses COPY FROM to load data directly from Polars DataFrames.

    Args:
        conn: KùzuDB connection for executing queries.

    Calls:
        conn.execute: Execute COPY FROM DataFrame statements

    Called By:
        run_demo: To demonstrate Polars integration

    See Also:
        insert_sample_data_cypher: Alternative using Cypher INSERT
    """
    logger.info("Inserting sample data via Polars DataFrames...")

    # Create DataFrames
    df_services = pl.DataFrame(
        {"name": ["api-gateway", "auth-svc"], "namespace": ["ingress", "auth"]}
    )

    df_pods = pl.DataFrame(
        {
            "name": ["api-gateway-pod-1", "auth-pod-1", "auth-pod-2"],
            "namespace": ["ingress", "auth", "auth"],
        }
    )

    logger.debug("Services DataFrame:\n%s", df_services)
    logger.debug("Pods DataFrame:\n%s", df_pods)

    # Copy directly from DataFrames (fast, zero-copy where possible)
    try:
        conn.execute("COPY Service FROM df_services")
        logger.debug("Copied services from DataFrame")
    except RuntimeError as e:
        logger.warning("Failed to copy services: %s", e)

    try:
        conn.execute("COPY Pod FROM df_pods")
        logger.debug("Copied pods from DataFrame")
    except RuntimeError as e:
        logger.warning("Failed to copy pods: %s", e)

    logger.info("Polars data inserted")


def create_relationships(conn: kuzu.Connection) -> None:
    """Create relationships between services and pods.

    Creates SELECTS edges connecting Service nodes to their Pod nodes.
    Uses MATCH-CREATE pattern to establish relationships.

    Args:
        conn: KùzuDB connection for executing queries.

    Calls:
        conn.execute: Execute Cypher MATCH-CREATE statements

    Called By:
        run_demo: To connect services to pods
        tests: To establish test relationships
    """
    logger.info("Creating relationships...")

    relationships = [
        ("frontend-svc", "frontend-pod-1"),
        ("frontend-svc", "frontend-pod-2"),
        ("backend-svc", "backend-pod-1"),
        ("database-svc", "db-pod-1"),
    ]

    for svc, pod in relationships:
        try:
            conn.execute(f"""
                MATCH (s:Service {{name: '{svc}'}}), (p:Pod {{name: '{pod}'}})
                CREATE (s)-[:SELECTS]->(p)
            """)
            logger.debug("Created relationship: %s -> %s", svc, pod)
        except RuntimeError as e:
            logger.warning("Failed to create relationship %s -> %s: %s", svc, pod, e)

    logger.info("Relationships created")


def query_all_services(conn: kuzu.Connection) -> list[dict[str, str]]:
    """Query all services in the database.

    Retrieves all Service nodes with their name and namespace properties.

    Args:
        conn: KùzuDB connection for executing queries.

    Returns:
        List of service dictionaries with 'name' and 'namespace' keys.

    Calls:
        conn.execute: Execute MATCH query

    Called By:
        run_demo: To display all services
        tests: To verify service insertion

    Example:
        >>> services = query_all_services(conn)
        >>> services[0]
        {'name': 'frontend-svc', 'namespace': 'default'}
    """
    logger.info("Querying all services...")
    result = conn.execute("MATCH (s:Service) RETURN s.name, s.namespace")

    services: list[dict[str, str]] = []
    while result.has_next():  # type: ignore[union-attr]
        row = result.get_next()  # type: ignore[union-attr]
        services.append({"name": str(row[0]), "namespace": str(row[1])})  # type: ignore[index]
        logger.debug("Found service: %s in %s", row[0], row[1])  # type: ignore[index]

    logger.info("Found %d services", len(services))
    return services


def query_pods_by_service(conn: kuzu.Connection, service_name: str) -> list[dict[str, str]]:
    """Query pods selected by a specific service.

    Traverses SELECTS relationships from a Service to find connected Pods.

    Args:
        conn: KùzuDB connection for executing queries.
        service_name: Name of the service to query.

    Returns:
        List of pod dictionaries with 'name' and 'namespace' keys.

    Calls:
        conn.execute: Execute MATCH with relationship traversal

    Called By:
        run_demo: To display pods for a specific service
        tests: To verify relationship traversal

    Example:
        >>> pods = query_pods_by_service(conn, "frontend-svc")
        >>> len(pods)
        2
    """
    logger.info("Querying pods for service: %s", service_name)
    result = conn.execute(f"""
        MATCH (s:Service {{name: '{service_name}'}})-[:SELECTS]->(p:Pod)
        RETURN p.name, p.namespace
    """)

    pods: list[dict[str, str]] = []
    while result.has_next():  # type: ignore[union-attr]
        row = result.get_next()  # type: ignore[union-attr]
        pods.append({"name": str(row[0]), "namespace": str(row[1])})  # type: ignore[index]
        logger.debug("Found pod: %s in %s", row[0], row[1])  # type: ignore[index]

    logger.info("Found %d pods for service %s", len(pods), service_name)
    return pods


def query_service_pod_graph(conn: kuzu.Connection) -> list[tuple[str, str]]:
    """Query the complete service-to-pod graph.

    Returns all Service-to-Pod edges in the graph, ordered by name.

    Args:
        conn: KùzuDB connection for executing queries.

    Returns:
        List of (service_name, pod_name) tuples representing edges.

    Calls:
        conn.execute: Execute MATCH query for all relationships

    Called By:
        run_demo: To display complete graph structure
        tests: To verify graph connectivity

    Example:
        >>> graph = query_service_pod_graph(conn)
        >>> ('frontend-svc', 'frontend-pod-1') in graph
        True
    """
    logger.info("Querying service-pod graph...")
    result = conn.execute("""
        MATCH (s:Service)-[:SELECTS]->(p:Pod)
        RETURN s.name, p.name
        ORDER BY s.name, p.name
    """)

    graph: list[tuple[str, str]] = []
    while result.has_next():  # type: ignore[union-attr]
        row = result.get_next()  # type: ignore[union-attr]
        graph.append((str(row[0]), str(row[1])))  # type: ignore[index]
        logger.debug("Edge: %s -> %s", row[0], row[1])  # type: ignore[index]

    logger.info("Found %d edges in graph", len(graph))
    return graph


def run_demo(db_path: Path = DEFAULT_DB_PATH, clean: bool = False) -> None:
    """Run the complete KùzuDB demo.

    Orchestrates the full demo workflow: database setup, schema creation,
    data insertion, and query execution with formatted output.

    Args:
        db_path: Path to database directory.
        clean: If True, delete existing database first.

    Calls:
        create_database: Initialize database
        create_schema: Define node and relationship tables
        insert_sample_data_cypher: Insert data via Cypher
        insert_sample_data_polars: Insert data via Polars
        create_relationships: Connect services to pods
        query_all_services: Display all services
        query_pods_by_service: Display pods for frontend-svc
        query_service_pod_graph: Display complete graph

    Called By:
        cli.demo_command: When 'study-kuzu-cli demo' is invoked

    Example:
        >>> run_demo(db_path=Path("./test_db"), clean=True)
        === All Services ===
          frontend-svc (namespace: default)
          ...
    """
    if clean and db_path.exists():
        logger.info("Cleaning existing database at %s", db_path)
        if db_path.is_dir():
            shutil.rmtree(db_path, ignore_errors=True)
        else:
            db_path.unlink()

    # Create database and connection
    db = create_database(db_path)
    conn = kuzu.Connection(db)

    # Setup schema
    create_schema(conn)

    # Insert data
    insert_sample_data_cypher(conn)
    insert_sample_data_polars(conn)

    # Create relationships
    create_relationships(conn)

    # Run queries
    print("\n=== All Services ===")
    services = query_all_services(conn)
    for svc in services:
        print(f"  {svc['name']} (namespace: {svc['namespace']})")

    print("\n=== Pods for frontend-svc ===")
    pods = query_pods_by_service(conn, "frontend-svc")
    for pod in pods:
        print(f"  {pod['name']} (namespace: {pod['namespace']})")

    print("\n=== Service -> Pod Graph ===")
    graph = query_service_pod_graph(conn)
    for svc_name, pod_name in graph:
        print(f"  {svc_name} -> {pod_name}")

    print(f"\nDatabase stored at: {db_path.absolute()}")
