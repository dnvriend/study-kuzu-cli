# Cypher Tutorial for KùzuDB

A hands-on tutorial for learning Cypher using Kubernetes resource modeling.

## What is Cypher?

Cypher is a declarative query language for graph databases. It uses ASCII-art syntax to describe patterns in graphs, making it intuitive to read and write.

## Core Concepts

### Nodes

Nodes represent entities in your graph. In Cypher, nodes are written with parentheses:

```
(n)           -- anonymous node
(p:Pod)       -- node with label "Pod"
(s:Service)   -- node with label "Service"
```

Think of nodes as the "things" in your system: Pods, Services, Deployments, Secrets.

### Relationships

Relationships connect nodes. They are written with arrows and brackets:

```
-[r]->        -- anonymous relationship (direction: left to right)
-[:SELECTS]-> -- relationship with type "SELECTS"
<-[:OWNS]-    -- relationship going right to left
```

Think of relationships as the "connections": Service SELECTS Pod, Deployment OWNS ReplicaSet.

### Properties

Both nodes and relationships can have properties (key-value pairs):

```
(p:Pod {name: 'nginx-pod', namespace: 'default'})
-[:SELECTS {port: 80}]->
```

## Setting Up the Schema

Before inserting data, you must define the schema. KùzuDB requires explicit table definitions.

### Create Node Tables

```cypher
-- Namespace: logical grouping of resources
CREATE NODE TABLE Namespace(name STRING, PRIMARY KEY (name));

-- Pod: smallest deployable unit
CREATE NODE TABLE Pod(
    name STRING,
    namespace STRING,
    image STRING,
    PRIMARY KEY (name)
);

-- Service: network endpoint for pods
CREATE NODE TABLE Service(
    name STRING,
    namespace STRING,
    type STRING,
    PRIMARY KEY (name)
);

-- Deployment: manages pod replicas
CREATE NODE TABLE Deployment(
    name STRING,
    namespace STRING,
    replicas INT64,
    PRIMARY KEY (name)
);

-- Secret: sensitive configuration data
CREATE NODE TABLE Secret(
    name STRING,
    namespace STRING,
    type STRING,
    PRIMARY KEY (name)
);

-- ConfigMap: non-sensitive configuration
CREATE NODE TABLE ConfigMap(
    name STRING,
    namespace STRING,
    PRIMARY KEY (name)
);
```

### Create Relationship Tables

```cypher
-- Namespace contains resources
CREATE REL TABLE CONTAINS(FROM Namespace TO Pod);
CREATE REL TABLE CONTAINS(FROM Namespace TO Service);
CREATE REL TABLE CONTAINS(FROM Namespace TO Deployment);

-- Service selects pods
CREATE REL TABLE SELECTS(FROM Service TO Pod);

-- Deployment manages pods
CREATE REL TABLE MANAGES(FROM Deployment TO Pod);

-- Pod uses secrets and configmaps
CREATE REL TABLE USES_SECRET(FROM Pod TO Secret);
CREATE REL TABLE USES_CONFIG(FROM Pod TO ConfigMap);
```

## Inserting Data

### CREATE - Add Single Nodes

```cypher
-- Create a namespace
CREATE (n:Namespace {name: 'production'});

-- Create a pod
CREATE (p:Pod {name: 'nginx-pod', namespace: 'production', image: 'nginx:1.25'});

-- Create a service
CREATE (s:Service {name: 'nginx-svc', namespace: 'production', type: 'ClusterIP'});

-- Create a deployment
CREATE (d:Deployment {name: 'nginx-deploy', namespace: 'production', replicas: 3});
```

### Create Relationships

Relationships connect existing nodes using MATCH + CREATE:

```cypher
-- Connect service to pod
MATCH (s:Service {name: 'nginx-svc'}), (p:Pod {name: 'nginx-pod'}) CREATE (s)-[:SELECTS]->(p);

-- Connect deployment to pod
MATCH (d:Deployment {name: 'nginx-deploy'}), (p:Pod {name: 'nginx-pod'}) CREATE (d)-[:MANAGES]->(p);

-- Connect namespace to resources
MATCH (n:Namespace {name: 'production'}), (p:Pod {name: 'nginx-pod'}) CREATE (n)-[:CONTAINS]->(p);
```

## Querying Data

### MATCH - Find Patterns

The MATCH clause finds patterns in the graph.

```cypher
-- Find all pods
MATCH (p:Pod) RETURN p.name, p.namespace, p.image;

-- Find all services
MATCH (s:Service) RETURN s.name, s.type;
```

### Pattern Matching with Relationships

```cypher
-- Find which pods a service selects
MATCH (s:Service {name: 'nginx-svc'})-[:SELECTS]->(p:Pod) RETURN s.name AS service, p.name AS pod;

-- Find all service-to-pod connections
MATCH (s:Service)-[:SELECTS]->(p:Pod) RETURN s.name, p.name;

-- Find pods managed by a deployment
MATCH (d:Deployment)-[:MANAGES]->(p:Pod) RETURN d.name AS deployment, p.name AS pod, d.replicas;
```

### Filtering with WHERE

```cypher
-- Find pods in production namespace
MATCH (p:Pod)
WHERE p.namespace = 'production'
RETURN p.name, p.image

-- Find deployments with more than 2 replicas
MATCH (d:Deployment)
WHERE d.replicas > 2
RETURN d.name, d.replicas

-- Find ClusterIP services
MATCH (s:Service)
WHERE s.type = 'ClusterIP'
RETURN s.name
```

### Multi-Hop Queries

```cypher
-- Find namespace -> deployment -> pod chain
MATCH (n:Namespace)-[:CONTAINS]->(d:Deployment)-[:MANAGES]->(p:Pod)
RETURN n.name AS namespace, d.name AS deployment, p.name AS pod

-- Find services that select pods from a specific deployment
MATCH (d:Deployment)-[:MANAGES]->(p:Pod)<-[:SELECTS]-(s:Service)
RETURN d.name AS deployment, p.name AS pod, s.name AS service
```

### Aggregations

```cypher
-- Count pods per namespace
MATCH (p:Pod)
RETURN p.namespace, count(p) AS pod_count

-- Count pods per deployment
MATCH (d:Deployment)-[:MANAGES]->(p:Pod)
RETURN d.name, count(p) AS managed_pods
```

### Ordering and Limiting

```cypher
-- Top 5 deployments by replica count
MATCH (d:Deployment)
RETURN d.name, d.replicas
ORDER BY d.replicas DESC
LIMIT 5

-- All pods sorted alphabetically
MATCH (p:Pod)
RETURN p.name
ORDER BY p.name
```

## Complete Example Session

Here's a full session creating a small K8s graph:

```cypher
-- 1. Create schema
CREATE NODE TABLE Namespace(name STRING, PRIMARY KEY (name))
CREATE NODE TABLE Pod(name STRING, namespace STRING, image STRING, PRIMARY KEY (name))
CREATE NODE TABLE Service(name STRING, namespace STRING, type STRING, PRIMARY KEY (name))
CREATE NODE TABLE Deployment(name STRING, namespace STRING, replicas INT64, PRIMARY KEY (name))
CREATE REL TABLE CONTAINS(FROM Namespace TO Pod)
CREATE REL TABLE SELECTS(FROM Service TO Pod)
CREATE REL TABLE MANAGES(FROM Deployment TO Pod)

-- 2. Create namespace
CREATE (n:Namespace {name: 'webapp'})

-- 3. Create deployment
CREATE (d:Deployment {name: 'frontend-deploy', namespace: 'webapp', replicas: 3})

-- 4. Create pods
CREATE (p1:Pod {name: 'frontend-pod-1', namespace: 'webapp', image: 'frontend:v1'})
CREATE (p2:Pod {name: 'frontend-pod-2', namespace: 'webapp', image: 'frontend:v1'})
CREATE (p3:Pod {name: 'frontend-pod-3', namespace: 'webapp', image: 'frontend:v1'})

-- 5. Create service
CREATE (s:Service {name: 'frontend-svc', namespace: 'webapp', type: 'LoadBalancer'})

-- 6. Create relationships
MATCH (d:Deployment {name: 'frontend-deploy'}), (p:Pod {name: 'frontend-pod-1'})
CREATE (d)-[:MANAGES]->(p)

MATCH (d:Deployment {name: 'frontend-deploy'}), (p:Pod {name: 'frontend-pod-2'})
CREATE (d)-[:MANAGES]->(p)

MATCH (d:Deployment {name: 'frontend-deploy'}), (p:Pod {name: 'frontend-pod-3'})
CREATE (d)-[:MANAGES]->(p)

MATCH (s:Service {name: 'frontend-svc'}), (p:Pod)
WHERE p.namespace = 'webapp'
CREATE (s)-[:SELECTS]->(p)

-- 7. Query the graph
MATCH (s:Service)-[:SELECTS]->(p:Pod)<-[:MANAGES]-(d:Deployment)
RETURN s.name AS service, p.name AS pod, d.name AS deployment
```

## Quick Reference

| Operation | Syntax |
|-----------|--------|
| Create node | `CREATE (n:Label {prop: 'value'})` |
| Create relationship | `MATCH (a:A), (b:B) CREATE (a)-[:REL]->(b)` |
| Find nodes | `MATCH (n:Label) RETURN n` |
| Find with filter | `MATCH (n:Label) WHERE n.prop = 'x' RETURN n` |
| Find relationships | `MATCH (a)-[:REL]->(b) RETURN a, b` |
| Count | `MATCH (n:Label) RETURN count(n)` |
| Order | `MATCH (n) RETURN n ORDER BY n.prop` |
| Limit | `MATCH (n) RETURN n LIMIT 10` |

## Next Steps

Use the REPL to practice:

```bash
# Start interactive mode
study-kuzu-cli repl

# Or run a single query
study-kuzu-cli query "MATCH (p:Pod) RETURN p.name"
```
