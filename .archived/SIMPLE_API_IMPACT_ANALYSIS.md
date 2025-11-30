# Simple API Design: Project Impact & Timeline Analysis

## 1. Overview
The proposed "Simple API" (`SIMPLE_API_DESIGN.md`) introduces a generic framework for rapid prototyping and feasibility testing. It centers around three core concepts: `Prototypes`, `Experiments`, and `Results`.

## 2. Impact Analysis

### 2.1 Technical Impact
*   **Architecture**: The design is modular and fits well within the existing FastAPI structure (`src/api`). It can be implemented as a new router/module without disrupting existing `users` or `auth` endpoints.
*   **Database**:
    *   Requires 3 new tables/collections: `prototypes`, `experiments`, `results`.
    *   Relationships: One-to-Many (Prototype -> Experiments -> Results).
    *   Status: Low risk. No migration of existing data needed.
*   **Authentication**:
    *   The design specifies `Authorization: Bearer {api_key}`.
    *   Impact: Needs integration with the existing `src/api/auth.py`. If "api_key" differs from the current JWT token approach, an API Key management system might need to be added to `User` models.

### 2.2 Complexity
*   **Low to Medium**. The CRUD operations are standard.
*   **Flexibility Challenge**: The design calls for flexible fields (`config`, `parameters`, `metrics` as objects). In a relational DB (SQL), this requires JSON columns. In NoSQL, it's native. Assuming SQLite/PostgreSQL (based on typical Python stacks), usage of JSONB or simple JSON strings is required.

### 2.3 Risk Assessment
*   **Risk Level**: 🟢 Low
*   **Justification**: Purely additive feature. No changes to core business logic required.
*   **Security**: Standard auth required. Input validation for the flexible JSON fields is the main security concern to prevent injection or payload bloat.

## 3. Implementation Timeline (Estimate)

Assuming 1 Senior Engineer.

### Phase 1: Foundation (Day 1)
*   Define Pydantic models (Schemas) based on `SIMPLE_API_DESIGN.md`.
*   Implement Database Models (ORM).
*   Set up API Router structure.

### Phase 2: Core Logic (Day 2)
*   Implement CRUD for `Prototypes`.
*   Implement CRUD for `Experiments`.
*   Unit tests for these models.

### Phase 3: Results & Aggregation (Day 3)
*   Implement `Results` ingestion endpoints.
*   Implement `Feasibility Report` aggregation logic.
*   Integration tests.

### Phase 4: Polish & Integration (Day 4)
*   Auth integration.
*   Swagger/OpenAPI documentation verification.
*   Final review and merge.

**Total Estimated Duration**: 3-4 Days.

## 4. Recommendations
1.  **JSON Storage**: Ensure the chosen database supports JSON types efficiently for the `config` and `metrics` fields.
2.  **Auth Consistency**: Align the "api_key" requirement with the existing JWT implementation or explicitly add "API Keys" as a user feature.
3.  **Pagination**: The design mentions pagination (`limit`, `offset`). Ensure this is implemented using a shared dependency to maintain consistency with `list_users`.
