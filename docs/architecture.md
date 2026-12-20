
# FitAgent AI - System Architecture

## 1. Architecture Overview

FitAgent AI follows a modular monolith architecture
with a separate frontend, backend, AI orchestration
layer, and shared data layer.

The architecture prioritizes maintainability,
extensibility, security, and incremental development.

## 2. High-Level Architecture

```mermaid
flowchart TD
    UI[React Frontend] --> API[FastAPI Backend]
    API --> AUTH[Authentication]
    API --> SERVICES[Business Services]
    API --> AI[AI Orchestration]

    SERVICES --> DB[(PostgreSQL)]

    AI --> SUP[Supervisor Agent]
    SUP --> W[Workout Agent]
    SUP --> P[Progress Agent]
    SUP --> R[Recovery Agent]
    SUP --> N[Nutrition Agent]
    SUP --> K[Research Agent]

    W --> TOOLS[Authorized Tool Layer]
    P --> TOOLS
    R --> TOOLS
    N --> TOOLS
    K --> RAG[RAG Pipeline]

    TOOLS --> SERVICES
    RAG --> VECTOR[(pgvector)]
    AI --> MEMORY[User Memory]
    MEMORY --> DB
    AI --> LLM[LLM Provider]
```

## 3. Frontend Architecture

Technologies:
- React
- TypeScript
- Tailwind CSS

Modules:
- Authentication
- User dashboard
- Workout planner
- Workout tracker
- Progress analytics
- Recovery journal
- Nutrition journal
- AI coach

The frontend communicates with the backend using
authenticated REST API requests.

## 4. Backend Architecture

Technologies:
- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic

Layers:
- API routes
- Request and response schemas
- Business services
- Data repositories
- Database models
- AI orchestration
- Security and configuration

Business logic remains independent of API routes
and database implementation.

## 5. AI Orchestration Architecture

LangGraph manages agent workflows, shared state,
conditional routing, and tool execution.

Agents:

### Supervisor Agent
Routes user requests to appropriate specialists.

### Workout Agent
Uses user preferences and workout history to
generate structured training plans.

### Progress Agent
Retrieves and analyzes historical training data.

### Recovery Agent
Summarizes self-reported recovery observations.

### Nutrition Agent
Reviews meal journals and provides general education.

### Research Agent
Retrieves relevant knowledge from reviewed sources.

Agent state includes:
- Authenticated user context
- User request
- Conversation context
- Retrieved information
- Tool results
- Structured response

## 6. RAG Architecture

Retrieval pipeline:

1. Collect reviewed fitness knowledge.
2. Parse and normalize documents.
3. Split documents into chunks.
4. Generate embeddings.
5. Store embeddings and metadata in pgvector.
6. Retrieve relevant document chunks.
7. Generate grounded responses with citations.

Retrieved documents are treated as untrusted data,
not executable agent instructions.

## 7. Data Architecture

PostgreSQL stores structured application data.

Core entities:
- Users
- User profiles
- Exercises
- Workout plans
- Workout sessions
- Workout sets
- Recovery logs
- Meal logs
- Conversations
- User memory

pgvector stores knowledge embeddings.

User-owned records must be isolated by user ID.

## 8. Security Architecture

- Secure password hashing
- Token-based authentication
- Authorization for user-owned resources
- Request validation using Pydantic
- Secret management through environment variables
- Protection against prompt injection
- Rate limiting
- Sensitive data protection
- User confirmation before significant AI actions

The AI layer must not provide medical diagnoses
or restrictive dieting prescriptions.

## 9. Observability and Evaluation

- Structured application logging
- Agent execution tracing
- LLM token usage and latency tracking
- Retrieval quality evaluation
- Response grounding evaluation
- Automated unit and integration tests
- Langfuse integration
- DeepEval integration

## 10. Deployment Architecture

Development:
- Local development environment
- PostgreSQL
- Docker Compose

Continuous integration:
- GitHub Actions
- Automated tests
- Linting and code validation

Production:
- Containerized backend
- Hosted frontend
- Managed PostgreSQL database
- Configurable LLM provider

## 11. Architectural Decisions

### ADR-001: Modular Monolith
Selected to reduce initial operational complexity
while preserving clear module boundaries.

### ADR-002: PostgreSQL and pgvector
Selected to support transactional application data
and vector search within a shared database.

### ADR-003: LangGraph
Selected to support conditional agent workflows,
shared state, and controlled tool execution.

### ADR-004: Provider-Agnostic LLM Integration
Models are accessed through a configurable interface
to reduce dependency on a single LLM provider.

### ADR-005: Incremental Development
Advanced AI, RAG, MCP, and observability capabilities
will be introduced after the core fitness platform
is functional and tested.
