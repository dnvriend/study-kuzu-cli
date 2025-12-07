"""Tests for KùzuDB demo module.

Validates database creation, schema setup, data insertion, relationship
creation, and query functionality using temporary test databases.

This module provides:
- Fixtures for temporary database setup
- Tests for all kuzu_demo functions

Key Components:
- temp_db_path: Fixture providing temporary database path
- db_connection: Fixture providing initialized database connection
- test_create_database: Verify database creation
- test_create_schema: Verify schema setup
- test_insert_sample_data_cypher: Verify Cypher data insertion
- test_create_relationships: Verify relationship creation
- test_query_pods_by_service: Verify service-to-pod queries
- test_query_service_pod_graph: Verify graph traversal

Dependencies:
- pytest: Test framework and fixtures
- kuzu: For database connections
- tempfile: For temporary directories
- shutil: For cleanup

Related Modules:
- study_kuzu_cli.kuzu_demo: Module under test

Example:
    >>> pytest tests/test_kuzu_demo.py -v

Note:
    This code was generated with assistance from AI coding tools
    and has been reviewed and tested by a human.
"""

import shutil
import tempfile
from pathlib import Path

import kuzu
import pytest

from study_kuzu_cli.kuzu_demo import (
    create_database,
    create_relationships,
    create_schema,
    insert_sample_data_cypher,
    query_all_services,
    query_pods_by_service,
    query_service_pod_graph,
)


@pytest.fixture
def temp_db_path() -> Path:
    """Create a temporary database path for testing.

    Provides a fresh temporary directory for each test, automatically
    cleaned up after test completion.

    Yields:
        Path to temporary database directory.

    Called By:
        db_connection: To create database at temporary path
        test_create_database: For database creation test
        test_create_schema: For schema test

    Note:
        Kuzu requires a non-existing path for database creation.
    """
    temp_dir = tempfile.mkdtemp(prefix="kuzu_test_")
    db_path = Path(temp_dir) / "test_db"
    yield db_path
    # Cleanup after test
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def db_connection(temp_db_path: Path) -> kuzu.Connection:
    """Create a database connection with schema for testing.

    Initializes a complete test database with schema already created.

    Args:
        temp_db_path: Temporary database path from fixture.

    Returns:
        KùzuDB connection ready for data operations.

    Calls:
        create_database: Initialize database
        create_schema: Set up node and relationship tables

    Called By:
        test_insert_sample_data_cypher: For data insertion test
        test_create_relationships: For relationship test
        test_query_pods_by_service: For query test
        test_query_service_pod_graph: For graph query test
    """
    db = create_database(temp_db_path)
    conn = kuzu.Connection(db)
    create_schema(conn)
    return conn


def test_create_database(temp_db_path: Path) -> None:
    """Test database creation.

    Verifies that create_database returns a valid database instance.

    Args:
        temp_db_path: Temporary database path from fixture.

    Calls:
        create_database: Function under test
    """
    db = create_database(temp_db_path)
    assert db is not None


def test_create_schema(temp_db_path: Path) -> None:
    """Test schema creation.

    Verifies that Service and Pod tables are created successfully.

    Args:
        temp_db_path: Temporary database path from fixture.

    Calls:
        create_database: Initialize database
        create_schema: Function under test
    """
    db = create_database(temp_db_path)
    conn = kuzu.Connection(db)
    create_schema(conn)

    # Verify tables exist by running a query
    result = conn.execute("MATCH (s:Service) RETURN count(s)")
    assert result.has_next()  # type: ignore[union-attr]


def test_insert_sample_data_cypher(db_connection: kuzu.Connection) -> None:
    """Test inserting data via Cypher.

    Verifies that sample services and pods are inserted correctly.

    Args:
        db_connection: Initialized database connection from fixture.

    Calls:
        insert_sample_data_cypher: Function under test
        query_all_services: Verify insertion
    """
    insert_sample_data_cypher(db_connection)

    # Verify services were inserted
    services = query_all_services(db_connection)
    assert len(services) >= 3
    service_names = [s["name"] for s in services]
    assert "frontend-svc" in service_names
    assert "backend-svc" in service_names


def test_create_relationships(db_connection: kuzu.Connection) -> None:
    """Test creating relationships between services and pods.

    Verifies that SELECTS relationships are created correctly.

    Args:
        db_connection: Initialized database connection from fixture.

    Calls:
        insert_sample_data_cypher: Set up test data
        create_relationships: Function under test
        query_service_pod_graph: Verify relationships
    """
    insert_sample_data_cypher(db_connection)
    create_relationships(db_connection)

    # Verify relationships were created
    graph = query_service_pod_graph(db_connection)
    assert len(graph) >= 1


def test_query_pods_by_service(db_connection: kuzu.Connection) -> None:
    """Test querying pods by service name.

    Verifies that relationship traversal returns correct pods.

    Args:
        db_connection: Initialized database connection from fixture.

    Calls:
        insert_sample_data_cypher: Set up test data
        create_relationships: Establish relationships
        query_pods_by_service: Function under test
    """
    insert_sample_data_cypher(db_connection)
    create_relationships(db_connection)

    pods = query_pods_by_service(db_connection, "frontend-svc")
    assert len(pods) == 2
    pod_names = [p["name"] for p in pods]
    assert "frontend-pod-1" in pod_names
    assert "frontend-pod-2" in pod_names


def test_query_service_pod_graph(db_connection: kuzu.Connection) -> None:
    """Test querying the complete service-pod graph.

    Verifies that all edges are returned correctly.

    Args:
        db_connection: Initialized database connection from fixture.

    Calls:
        insert_sample_data_cypher: Set up test data
        create_relationships: Establish relationships
        query_service_pod_graph: Function under test
    """
    insert_sample_data_cypher(db_connection)
    create_relationships(db_connection)

    graph = query_service_pod_graph(db_connection)
    assert len(graph) == 4

    # Verify specific edges
    assert ("frontend-svc", "frontend-pod-1") in graph
    assert ("frontend-svc", "frontend-pod-2") in graph
    assert ("backend-svc", "backend-pod-1") in graph
    assert ("database-svc", "db-pod-1") in graph
