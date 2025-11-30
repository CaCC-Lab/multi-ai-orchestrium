# Simple API Production Migration: Impact & Timeline Analysis

## 1. Overview
The "Simple API" for prototyping (`src/api/prototyping.py`) is currently implemented with **in-memory storage**. To make this feature production-ready and ensure data persistence across restarts, we need to migrate to a relational database (SQLite/PostgreSQL), aligning with the project's existing architecture.

## 2. Impact Analysis

### 2.1 Technical Impact
*   **Database Schema**:
    *   **New Tables**: Requires creating 3 tables: `prototypes`, `experiments`, `results`.
    *   **JSON Support**: The `config`, `parameters`, and `metrics` fields are unstructured dictionaries. We must use a JSON-compatible column type (`JSON` in PostgreSQL, `TEXT` containing JSON in SQLite) to maintain flexibility.
    *   **Foreign Keys**: standard relationships (`prototypes.id` <- `experiments.prototype_id`, `experiments.id` <- `results.experiment_id`).
*   **Codebase**:
    *   **Refactoring**: `src/api/prototyping.py` needs to be refactored to remove global dicts (`prototypes_db`, etc.) and instead use the `Session` dependency from `src.db.session`.
    *   **Models**: Create SQLAlchemy models in `src/db/models.py` (or a new module) mirroring the Pydantic models.
*   **Dependencies**:
    *   No new external dependencies required (SQLAlchemy and drivers are likely already present).

### 2.2 Risk Assessment
*   **Risk Level**: 🟢 **Low**
*   **Data Integrity**: Since current storage is in-memory, there is no legacy data migration risk (data is lost on restart anyway).
*   **Availability**: A brief downtime or rebuild is required to apply database migrations, but as this is a new feature, impact is minimal.

### 2.3 Complexity
*   **Low**. The data model is straightforward. The main complexity lies in ensuring the JSON serialization/deserialization works smoothly with the chosen ORM/Database.

## 3. Implementation Timeline (Estimate)

Assuming 1 Engineer.

### Phase 1: Database Modeling (Day 1)
*   Create SQLAlchemy models for `Prototype`, `Experiment`, `Result`.
*   Create Alembic migration script (if Alembic is used) or schema initialization script.
*   Verify JSON column behavior with tests.

### Phase 2: Refactoring API Logic (Day 1-2)
*   Replace global `dict` operations with Database Session operations (CRUD).
*   Update `get`, `list`, `create`, `update`, `delete` endpoints to use SQL queries.
*   Ensure pagination (`limit`, `offset`) is done at the SQL level for performance.

### Phase 3: Testing & Verification (Day 2)
*   Update `test_prototyping_api.py` to use a test database fixture instead of relying on in-memory state.
*   Verify cascading deletes (deleting a Prototype should delete linked Experiments/Results).

**Total Estimated Duration**: 2 Days.

## 4. Recommendations
1.  **Use SQLite for Dev/Test**: Continue using SQLite for local development to keep it lightweight, but ensure the JSON storage implementation is compatible with PostgreSQL for production.
2.  **Soft Deletes**: Consider implementing "soft deletes" (adding `deleted_at` column) instead of hard deletes for Prototypes, as historical feasibility data might be valuable even if the prototype is discarded.
3.  **Transaction Management**: Ensure atomic operations, especially when creating related entities or performing cascade deletes.
