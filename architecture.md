# AI CRM for Small Businesses — Architecture Document

**Version:** 1.0.0
**Status:** Authoritative Reference
**Last Updated:** 2026-07-18

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Folder Structure](#2-folder-structure)
3. [Database Schema](#3-database-schema)
4. [ER Diagram](#4-er-diagram)
5. [API Endpoints](#5-api-endpoints)
6. [Service Layer](#6-service-layer)
7. [Repository Layer](#7-repository-layer)
8. [Authentication Flow](#8-authentication-flow)
9. [AI Integration Architecture](#9-ai-integration-architecture)
10. [Deployment Architecture](#10-deployment-architecture)
11. [Key Architectural Decisions](#11-key-architectural-decisions)

---

## 1. System Overview

### What We're Building

A multi-tenant AI-powered CRM designed for small businesses (5-50 employees). The system centralizes customer management, sales pipelines, communication tracking, and provides AI-driven insights — without requiring enterprise-grade budgets or infrastructure.

### Design Principles

| Principle | Rationale |
|-----------|-----------|
| **Multi-tenancy by design** | Every query is tenant-scoped. No data leakage is acceptable. Row-level isolation via `tenant_id` on every table. |
| **Offline-first API design** | REST endpoints return deterministic, cacheable responses. Frontend can work with stale data gracefully. |
| **AI as augmentation, not replacement** | AI suggests; humans decide. Every AI output is marked with confidence scores and review states. |
| **Defense in depth** | Auth at gateway, tenant isolation at repository, validation at service, input sanitization at controller. |
| **Convention over configuration** | FastAPI auto-docs, SQLAlchemy naming conventions, Alembic auto-generation. Minimize cognitive overhead. |

### High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                  │
│  │  React SPA  │  │ Mobile PWA  │  │  Admin UI   │                  │
│  │  (Vite+TS)  │  │  (optional) │  │  (internal) │                  │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘                  │
└─────────┼────────────────┼────────────────┼──────────────────────────┘
          │                │                │
          └────────────────┼────────────────┘
                           │ HTTPS
┌──────────────────────────┼──────────────────────────────────────────┐
│                     API GATEWAY                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  FastAPI + Uvicorn + Gunicorn                                │   │
│  │  - Rate Limiting (per-tenant)                                │   │
│  │  - CORS                                                      │   │
│  │  - JWT Validation Middleware                                 │   │
│  │  - Request ID Propagation                                    │   │
│  └──────────────────────────┬───────────────────────────────────┘   │
└─────────────────────────────┼───────────────────────────────────────┘
                              │
┌─────────────────────────────┼───────────────────────────────────────┐
│                     APPLICATION LAYER                                │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐            │
│  │ Controllers │  │   Services   │  │  AI Services    │            │
│  │  (Routers)  │→ │  (Business)  │→ │  (OpenAI/Gemi)  │            │
│  └─────────────┘  └──────┬───────┘  └─────────────────┘            │
│                          │                                          │
│  ┌─────────────┐  ┌──────┴───────┐  ┌─────────────────┐            │
│  │   Schemas   │  │ Repositories │  │  External Svc   │            │
│  │  (Pydantic) │  │  (Data Access)│ │  (Cloudinary)   │            │
│  └─────────────┘  └──────┬───────┘  └─────────────────┘            │
└──────────────────────────┼──────────────────────────────────────────┘
                           │
┌──────────────────────────┼──────────────────────────────────────────┐
│                     DATA LAYER                                      │
│  ┌───────────────────────┴────────────────────────────────────┐    │
│  │  PostgreSQL (via SQLAlchemy ORM + Alembic Migrations)      │    │
│  └────────────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Redis (Sessions, Caching, Rate Limit Counters)           │    │
│  └────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. Folder Structure

### Why This Structure

```
crm/
├── frontend/                        # React SPA (Vite + TypeScript)
│   ├── public/                      # Static assets served as-is
│   ├── src/
│   │   ├── assets/                  # Images, fonts, SVGs processed by Vite
│   │   ├── components/              # Reusable UI components
│   │   │   ├── ui/                  # Primitive components (Button, Input, Modal)
│   │   │   ├── layout/             # Layout shells (Sidebar, Header, PageWrapper)
│   │   │   └── features/           # Domain-specific composite components
│   │   │       ├── contacts/
│   │   │       ├── deals/
│   │   │       ├── pipeline/
│   │   │       ├── activities/
│   │   │       ├── ai/
│   │   │       └── dashboard/
│   │   ├── pages/                   # Route-level components (one per route)
│   │   ├── hooks/                   # Custom React hooks
│   │   ├── services/                # API client functions (fetch wrappers)
│   │   ├── stores/                  # Zustand stores (state management)
│   │   ├── types/                   # TypeScript type definitions
│   │   ├── utils/                   # Pure utility functions
│   │   ├── lib/                     # Third-party library wrappers
│   │   ├── App.tsx                  # Root component with routing
│   │   └── main.tsx                 # Entry point
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── postcss.config.js
│   └── package.json
│
├── backend/                         # Python FastAPI application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI app factory, middleware registration
│   │   ├── config.py               # Pydantic Settings (env-based configuration)
│   │   ├── dependencies.py          # FastAPI dependency injection functions
│   │   │
│   │   ├── api/                     # HTTP layer (thin controllers)
│   │   │   ├── __init__.py
│   │   │   ├── v1/                  # API versioning
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py        # Aggregates all v1 routers
│   │   │   │   ├── auth.py
│   │   │   │   ├── users.py
│   │   │   │   ├── contacts.py
│   │   │   │   ├── companies.py
│   │   │   │   ├── deals.py
│   │   │   │   ├── activities.py
│   │   │   │   ├── pipeline.py
│   │   │   │   ├── ai.py
│   │   │   │   ├── uploads.py
│   │   │   │   └── dashboard.py
│   │   │   └── deps.py             # API-specific dependencies
│   │   │
│   │   ├── core/                    # Framework-agnostic business logic
│   │   │   ├── __init__.py
│   │   │   ├── security.py         # JWT creation/verification, password hashing
│   │   │   ├── exceptions.py       # Custom exception classes + handlers
│   │   │   ├── middleware.py        # Custom middleware (request ID, tenant context)
│   │   │   └── events.py           # Event bus for cross-cutting concerns
│   │   │
│   │   ├── models/                  # SQLAlchemy ORM models
│   │   │   ├── __init__.py          # Re-exports all models (for Alembic discovery)
│   │   │   ├── base.py             # Base model class with common columns
│   │   │   ├── tenant.py
│   │   │   ├── user.py
│   │   │   ├── contact.py
│   │   │   ├── company.py
│   │   │   ├── deal.py
│   │   │   ├── activity.py
│   │   │   ├── note.py
│   │   │   ├── tag.py
│   │   │   └── ai_insight.py
│   │   │
│   │   ├── schemas/                 # Pydantic models for validation + serialization
│   │   │   ├── __init__.py
│   │   │   ├── base.py             # Shared schema config
│   │   │   ├── auth.py
│   │   │   ├── user.py
│   │   │   ├── contact.py
│   │   │   ├── company.py
│   │   │   ├── deal.py
│   │   │   ├── activity.py
│   │   │   ├── note.py
│   │   │   ├── ai.py
│   │   │   ├── dashboard.py
│   │   │   └── common.py           # Pagination, filter, sort schemas
│   │   │
│   │   ├── services/                # Business logic layer
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── user_service.py
│   │   │   ├── contact_service.py
│   │   │   ├── company_service.py
│   │   │   ├── deal_service.py
│   │   │   ├── activity_service.py
│   │   │   ├── ai_service.py
│   │   │   ├── ai_prompt_builder.py
│   │   │   ├── upload_service.py
│   │   │   └── dashboard_service.py
│   │   │
│   │   ├── repositories/            # Data access layer
│   │   │   ├── __init__.py
│   │   │   ├── base.py             # Generic CRUD repository
│   │   │   ├── user_repository.py
│   │   │   ├── contact_repository.py
│   │   │   ├── company_repository.py
│   │   │   ├── deal_repository.py
│   │   │   ├── activity_repository.py
│   │   │   └── ai_repository.py
│   │   │
│   │   └── utils/                   # Utility functions
│   │       ├── __init__.py
│   │       ├── pagination.py
│   │       └── validators.py
│   │
│   ├── alembic/                     # Database migration management
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/               # Auto-generated migration files
│   │
│   ├── alembic.ini
│   ├── pyproject.toml              # Project metadata, dependencies, tool config
│   ├── requirements.txt            # Pinned production dependencies
│   └── .env.example
│
├── docker/                          # Docker configuration
│   ├── Dockerfile.backend
│   └── Dockerfile.frontend
│
├── docker-compose.yml               # Local development orchestration
├── railway.toml                     # Railway deployment config
├── .github/
│   └── workflows/
│       ├── ci.yml                   # Lint, test, type-check on PR
│       └── deploy.yml               # Auto-deploy on main
├── .gitignore
├── .env.example
└── README.md
```

### Structure Rationale

| Decision | Why |
|----------|-----|
| **`api/v1/` versioning** | Breaking changes are inevitable. Versioning from day one avoids URL-rewrite hell. We can maintain two versions during migration periods. |
| **Separate `schemas/` from `models/`** | ORM models should never leak to the API. Pydantic schemas control the contract. A `UserDB` model has `hashed_password`; `UserResponse` never exposes it. |
| **Generic `base.py` in repositories** | 80% of data access is CRUD. Writing it once with generics (`Repository[T]`) eliminates repetition. Custom queries live in specific repositories that extend the base. |
| **`core/` is framework-free** | Security logic, exceptions, and events should be testable without FastAPI. This keeps business logic portable if we ever switch frameworks. |
| **`ai_prompt_builder.py` as a separate file** | Prompt engineering is iterative and high-churn. Isolating prompt templates from AI orchestration logic prevents merge conflicts and enables rapid iteration. |
| **Frontend `features/` co-location** | Components are grouped by domain, not by type. `features/deals/DealCard.tsx` is findable; `components/DealCard.tsx` in a flat structure is not. |

---

## 3. Database Schema

### Design Principles for the Schema

1. **Every table has `tenant_id`** — Non-negotiable multi-tenancy isolation at the row level.
2. **UUIDs as primary keys** — No sequential ID leakage. Safe for public-facing APIs. No collision risk across tenants.
3. **Soft deletes** — `deleted_at` column preserves data for audit trails and accidental deletions.
4. **Timestamps on everything** — `created_at`, `updated_at` for free. Enables cache invalidation, audit logs, debugging.
5. **No ENUMs in the database** — We use `String` columns with application-level validation. Database ENUMs require migrations to modify; strings are flexible and self-documenting in JSON APIs.

### Tables

#### `tenants`

```sql
CREATE TABLE tenants (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(255) NOT NULL,
    slug            VARCHAR(100) NOT NULL UNIQUE,
    plan            VARCHAR(50) NOT NULL DEFAULT 'free',
    settings        JSONB NOT NULL DEFAULT '{}',
    is_active       BOOLEAN NOT NULL DEFAULT true,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

**Why `slug`?** — Subdomain-ready. `acme.crm.app` maps to `tenants.slug = 'acme'`. Also used in URL paths for white-labeling.

**Why `JSONB settings`?** — Tenant-specific configuration (theme, AI preferences, feature flags) varies per plan tier. A JSONB column avoids an EAV anti-pattern while remaining queryable.

---

#### `users`

```sql
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    email           VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name       VARCHAR(255) NOT NULL,
    role            VARCHAR(50) NOT NULL DEFAULT 'member',
    avatar_url      TEXT,
    is_active       BOOLEAN NOT NULL DEFAULT true,
    last_login_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ,
    UNIQUE(tenant_id, email)
);
```

**Why `UNIQUE(tenant_id, email)` instead of global unique email?** — A user could theoretically belong to multiple tenants with different emails, or a shared email (like `admin@acme.com`) could exist across tenants. Tenant-scoped uniqueness is the correct constraint.

**Why `hashed_password` and not OAuth-only?** — Small businesses often lack SSO infrastructure. We support both password auth and OAuth (Google) but keep passwords as the baseline.

---

#### `contacts`

```sql
CREATE TABLE contacts (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    first_name      VARCHAR(100) NOT NULL,
    last_name       VARCHAR(100),
    email           VARCHAR(255),
    phone           VARCHAR(50),
    company_id      UUID REFERENCES companies(id) ON DELETE SET NULL,
    job_title       VARCHAR(100),
    source          VARCHAR(50),
    lifecycle_stage VARCHAR(50) NOT NULL DEFAULT 'lead',
    owner_id        UUID REFERENCES users(id) ON DELETE SET NULL,
    custom_fields   JSONB NOT NULL DEFAULT '{}',
    avatar_url      TEXT,
    is_active       BOOLEAN NOT NULL DEFAULT true,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ
);

CREATE INDEX idx_contacts_tenant ON contacts(tenant_id);
CREATE INDEX idx_contacts_company ON contacts(company_id);
CREATE INDEX idx_contacts_owner ON contacts(owner_id);
CREATE INDEX idx_contacts_email ON contacts(tenant_id, email);
CREATE INDEX idx_contacts_lifecycle ON contacts(tenant_id, lifecycle_stage);
```

**Why `custom_fields JSONB`?** — Every small business has unique data needs (industry, birthday, referral source). Custom fields in JSONB avoid schema-level migrations for every new field while remaining queryable and indexable via GIN indexes.

**Why `lifecycle_stage`?** — Core CRM concept. Tracks the contact's progression: `lead` → `opportunity` → `customer` → `evangelist`. This drives pipeline filtering, dashboard metrics, and AI recommendations.

---

#### `companies`

```sql
CREATE TABLE companies (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    name            VARCHAR(255) NOT NULL,
    domain          VARCHAR(255),
    industry        VARCHAR(100),
    size            VARCHAR(50),
    address         JSONB,
    logo_url        TEXT,
    owner_id        UUID REFERENCES users(id) ON DELETE SET NULL,
    annual_revenue  NUMERIC(15, 2),
    custom_fields   JSONB NOT NULL DEFAULT '{}',
    is_active       BOOLEAN NOT NULL DEFAULT true,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ
);

CREATE INDEX idx_companies_tenant ON companies(tenant_id);
CREATE INDEX idx_companies_name ON companies(tenant_id, name);
CREATE INDEX idx_companies_domain ON companies(domain);
```

---

#### `deals`

```sql
CREATE TABLE deals (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    title           VARCHAR(255) NOT NULL,
    value           NUMERIC(15, 2) NOT NULL DEFAULT 0,
    currency        VARCHAR(3) NOT NULL DEFAULT 'USD',
    stage           VARCHAR(50) NOT NULL DEFAULT 'qualification',
    probability     INTEGER NOT NULL DEFAULT 0,
    contact_id      UUID REFERENCES contacts(id) ON DELETE SET NULL,
    company_id      UUID REFERENCES companies(id) ON DELETE SET NULL,
    owner_id        UUID REFERENCES users(id) ON DELETE SET NULL,
    expected_close DATE,
    closed_at       TIMESTAMPTZ,
    lost_reason     TEXT,
    source          VARCHAR(50),
    custom_fields   JSONB NOT NULL DEFAULT '{}',
    is_active       BOOLEAN NOT NULL DEFAULT true,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ
);

CREATE INDEX idx_deals_tenant ON deals(tenant_id);
CREATE INDEX idx_deals_stage ON deals(tenant_id, stage);
CREATE INDEX idx_deals_owner ON deals(owner_id);
CREATE INDEX idx_deals_expected_close ON deals(expected_close);
CREATE INDEX idx_deals_contact ON deals(contact_id);
CREATE INDEX idx_deals_company ON deals(company_id);
```

**Why `probability` alongside `stage`?** — Stage-to-probability mapping is a starting point, but sales teams override probabilities based on gut feel. Storing it explicitly allows AI to learn from actual close rates vs. declared probabilities.

---

#### `activities`

```sql
CREATE TABLE activities (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    type            VARCHAR(50) NOT NULL,
    subject         VARCHAR(255) NOT NULL,
    description     TEXT,
    contact_id      UUID REFERENCES contacts(id) ON DELETE SET NULL,
    deal_id         UUID REFERENCES deals(id) ON DELETE SET NULL,
    company_id      UUID REFERENCES companies(id) ON DELETE SET NULL,
    user_id         UUID NOT NULL REFERENCES users(id),
    scheduled_at    TIMESTAMPTZ,
    completed_at    TIMESTAMPTZ,
    duration_mins   INTEGER,
    outcome         VARCHAR(50),
    ai_summary      TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ
);

CREATE INDEX idx_activities_tenant ON activities(tenant_id);
CREATE INDEX idx_activities_contact ON activities(contact_id);
CREATE INDEX idx_activities_deal ON activities(deal_id);
CREATE INDEX idx_activities_scheduled ON activities(scheduled_at);
CREATE INDEX idx_activities_user ON activities(user_id);
```

**Why `ai_summary` on activities?** — Call transcripts and meeting notes can be summarized by AI. Storing the summary alongside the activity avoids re-computation and enables quick scanning in the timeline view.

---

#### `notes`

```sql
CREATE TABLE notes (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    content         TEXT NOT NULL,
    contact_id      UUID REFERENCES contacts(id) ON DELETE SET NULL,
    deal_id         UUID REFERENCES deals(id) ON DELETE SET NULL,
    company_id      UUID REFERENCES companies(id) ON DELETE SET NULL,
    user_id         UUID NOT NULL REFERENCES users(id),
    is_pinned       BOOLEAN NOT NULL DEFAULT false,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ
);
```

---

#### `tags` and `taggables` (Polymorphic Tagging)

```sql
CREATE TABLE tags (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    name            VARCHAR(100) NOT NULL,
    color           VARCHAR(7),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(tenant_id, name)
);

CREATE TABLE taggables (
    tag_id          UUID NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    entity_type     VARCHAR(50) NOT NULL,
    entity_id       UUID NOT NULL,
    PRIMARY KEY (tag_id, entity_type, entity_id)
);

CREATE INDEX idx_taggables_entity ON taggables(entity_type, entity_id);
```

**Why polymorphic tagging instead of junction tables per entity?** — A single `taggables` table avoids duplicating tag infrastructure for contacts, deals, and companies. The tradeoff (no FK on `entity_id`) is acceptable because the application layer enforces referential integrity. PostgreSQL's lack of native polymorphic FKs is the industry-standard constraint here.

---

#### `ai_insights`

```sql
CREATE TABLE ai_insights (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    entity_type     VARCHAR(50) NOT NULL,
    entity_id       UUID NOT NULL,
    insight_type    VARCHAR(50) NOT NULL,
    content         JSONB NOT NULL,
    confidence      NUMERIC(3, 2),
    model_version   VARCHAR(100),
    is_accepted     BOOLEAN,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at      TIMESTAMPTZ
);

CREATE INDEX idx_ai_insights_entity ON ai_insights(tenant_id, entity_type, entity_id);
CREATE INDEX idx_ai_insights_type ON ai_insights(tenant_id, insight_type);
CREATE INDEX idx_ai_insights_expires ON ai_insights(expires_at);
```

**Why `is_accepted`?** — Feedback loop. When users accept or dismiss AI suggestions, we use this data for prompt tuning and model evaluation. This is how the AI gets better over time without fine-tuning.

**Why `expires_at`?** — AI insights are time-sensitive. A "churn risk" insight from 6 months ago is stale. TTL-based cleanup keeps the table performant and the UI relevant.

---

#### `audit_log`

```sql
CREATE TABLE audit_log (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id),
    user_id         UUID REFERENCES users(id),
    action          VARCHAR(50) NOT NULL,
    entity_type     VARCHAR(50) NOT NULL,
    entity_id       UUID NOT NULL,
    old_values      JSONB,
    new_values      JSONB,
    ip_address      INET,
    user_agent      TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_log_entity ON audit_log(tenant_id, entity_type, entity_id);
CREATE INDEX idx_audit_log_user ON audit_log(user_id);
CREATE INDEX idx_audit_log_created ON audit_log(created_at);
```

**Why separate table instead of trigger-based?** — Application-level auditing gives us control over what's logged, reduces trigger complexity, and allows batching. Triggers are a maintenance burden that scales poorly with schema changes.

---

## 4. ER Diagram

```
┌─────────────┐       ┌──────────────────┐       ┌─────────────┐
│   tenants   │──1:N──│      users       │──1:N──│  contacts   │
└─────────────┘       └──────────────────┘       └──────┬──────┘
       │                      │                         │
       │1:N                   │1:N                      │N:1
       │                      │                         │
┌──────┴──────┐       ┌──────┴──────┐          ┌───────┴───────┐
│    tags     │──M:N──│   deals     │──────────│   companies   │
└─────────────┘       └──────┬──────┘          └───────────────┘
       │                     │1:N                     │
       │M:N                  │                        │
       │              ┌──────┴──────┐                 │1:N
       └──────────────│  activities │─────────────────┘
                      └─────────────┘
                             │
                      ┌──────┴──────┐
                      │    notes    │
                      └─────────────┘

       ┌──────────────┐
       │ ai_insights  │──── (polymorphic: entity_type + entity_id)
       └──────────────┘

       ┌──────────────┐
       │  audit_log   │──── (polymorphic: entity_type + entity_id)
       └──────────────┘
```

**Relationships:**

| Relationship | Type | FK Location |
|-------------|------|-------------|
| Tenant → Users | 1:N | `users.tenant_id` |
| Tenant → Contacts | 1:N | `contacts.tenant_id` |
| User → Contacts (owner) | 1:N | `contacts.owner_id` |
| Company → Contacts | 1:N | `contacts.company_id` |
| Contact → Deals | 1:N | `deals.contact_id` |
| Company → Deals | 1:N | `deals.company_id` |
| User → Deals (owner) | 1:N | `deals.owner_id` |
| Contact → Activities | 1:N | `activities.contact_id` |
| Deal → Activities | 1:N | `activities.deal_id` |
| Company → Activities | 1:N | `activities.company_id` |
| Tags → Entities (polymorphic) | M:N | `taggables` join table |

---

## 5. API Endpoints

### Endpoint Design Principles

1. **Nouns, not verbs** — `/contacts` not `/getContacts`
2. **Plural resources** — Consistent, predictable
3. **Nested for context, flat for access** — Both `/deals?contact_id=X` and `/contacts/X/deals` work
4. **Filter via query params** — `?stage=qualification&owner_id=X`
5. **Cursor-based pagination** — `?cursor=<uuid>&limit=25` for large datasets
6. **Consistent response envelope** — Always `{ "data": ..., "meta": { "total": N, "next_cursor": "..." } }`

### Authentication

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/auth/register` | Register new user + tenant | Public |
| POST | `/api/v1/auth/login` | Email/password login | Public |
| POST | `/api/v1/auth/refresh` | Refresh access token | Refresh token |
| POST | `/api/v1/auth/logout` | Invalidate refresh token | Bearer |
| POST | `/api/v1/auth/forgot-password` | Send password reset email | Public |
| POST | `/api/v1/auth/reset-password` | Reset with token | Public |
| GET | `/api/v1/auth/me` | Current user profile | Bearer |

### Contacts

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/contacts` | List contacts (paginated, filterable) | Bearer |
| POST | `/api/v1/contacts` | Create contact | Bearer |
| GET | `/api/v1/contacts/{id}` | Get contact detail | Bearer |
| PATCH | `/api/v1/contacts/{id}` | Update contact | Bearer |
| DELETE | `/api/v1/contacts/{id}` | Soft delete contact | Bearer |
| GET | `/api/v1/contacts/{id}/activities` | Contact activity timeline | Bearer |
| GET | `/api/v1/contacts/{id}/deals` | Contact's deals | Bearer |
| POST | `/api/v1/contacts/bulk-import` | CSV/Excel import | Bearer |
| POST | `/api/v1/contacts/bulk-update` | Bulk lifecycle stage change | Bearer |

### Companies

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/companies` | List companies | Bearer |
| POST | `/api/v1/companies` | Create company | Bearer |
| GET | `/api/v1/companies/{id}` | Get company detail | Bearer |
| PATCH | `/api/v1/companies/{id}` | Update company | Bearer |
| DELETE | `/api/v1/companies/{id}` | Soft delete company | Bearer |
| GET | `/api/v1/companies/{id}/contacts` | Company contacts | Bearer |
| GET | `/api/v1/companies/{id}/deals` | Company deals | Bearer |

### Deals

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/deals` | List deals (filterable by stage, owner) | Bearer |
| POST | `/api/v1/deals` | Create deal | Bearer |
| GET | `/api/v1/deals/{id}` | Get deal detail | Bearer |
| PATCH | `/api/v1/deals/{id}` | Update deal | Bearer |
| DELETE | `/api/v1/deals/{id}` | Soft delete deal | Bearer |
| PATCH | `/api/v1/deals/{id}/stage` | Move deal in pipeline | Bearer |
| GET | `/api/v1/deals/pipeline` | Pipeline board view (grouped by stage) | Bearer |

### Activities

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/activities` | List activities | Bearer |
| POST | `/api/v1/activities` | Create activity | Bearer |
| GET | `/api/v1/activities/{id}` | Get activity detail | Bearer |
| PATCH | `/api/v1/activities/{id}` | Update activity | Bearer |
| DELETE | `/api/v1/activities/{id}` | Delete activity | Bearer |
| PATCH | `/api/v1/activities/{id}/complete` | Mark as completed | Bearer |

### AI

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/ai/summarize-contact/{id}` | AI contact summary | Bearer |
| POST | `/api/v1/ai/suggest-next-action/{id}` | AI next action for deal | Bearer |
| POST | `/api/v1/ai/churn-risk/{id}` | AI churn risk analysis | Bearer |
| POST | `/api/v1/ai/generate-email` | AI email drafting | Bearer |
| GET | `/api/v1/ai/insights/{entity_type}/{id}` | Get cached insights | Bearer |
| POST | `/api/v1/ai/insights/{id}/accept` | Accept AI suggestion | Bearer |
| POST | `/api/v1/ai/insights/{id}/dismiss` | Dismiss AI suggestion | Bearer |
| POST | `/api/v1/ai/chat` | General AI assistant chat | Bearer |

### Dashboard

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/dashboard/summary` | KPI summary (deals, contacts, revenue) | Bearer |
| GET | `/api/v1/dashboard/pipeline` | Pipeline value by stage | Bearer |
| GET | `/api/v1/dashboard/activities` | Upcoming + overdue activities | Bearer |
| GET | `/api/v1/dashboard/forecast` | Revenue forecast | Bearer |

### Tags

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/tags` | List tags | Bearer |
| POST | `/api/v1/tags` | Create tag | Bearer |
| POST | `/api/v1/tags/{id}/entities` | Tag an entity | Bearer |
| DELETE | `/api/v1/tags/{id}/entities` | Untag an entity | Bearer |

### File Uploads

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/uploads/avatar` | Upload user/contact avatar | Bearer |
| POST | `/api/v1/uploads/document` | Upload document | Bearer |

---

## 6. Service Layer

### Why a Service Layer

Controllers (routers) should be **thin** — they validate input, call services, and format output. Business logic lives in services because:

1. **Testability** — Services can be unit-tested without HTTP overhead.
2. **Reusability** — The same `DealService.close_deal()` is used by the API, a webhook handler, and a background job.
3. **Separation of concerns** — Authorization rules, validation, and orchestration don't belong in route handlers.

### Service Contracts

```python
# Conceptual structure — NOT implementation code

class ContactService:
    """
    Orchestrates contact business logic.
    Dependencies: ContactRepository, CompanyRepository, AIService, AuditService
    """

    def create_contact(self, tenant_id: UUID, data: ContactCreate, user_id: UUID) -> Contact:
        """Validates business rules, creates contact, logs audit, triggers AI enrichment."""
        ...

    def get_contact_timeline(self, tenant_id: UUID, contact_id: UUID) -> list[Activity]:
        """Returns chronological activity + note timeline for a contact."""
        ...

    def bulk_import(self, tenant_id: UUID, file: UploadFile, user_id: UUID) -> ImportResult:
        """Parses CSV, validates rows, creates contacts, returns success/error summary."""
        ...


class DealService:
    """
    Manages deal lifecycle and pipeline operations.
    Dependencies: DealRepository, ContactRepository, AIService, ActivityService
    """

    def create_deal(self, tenant_id: UUID, data: DealCreate, user_id: UUID) -> Deal:
        """Creates deal, validates contact/company exist in tenant."""
        ...

    def move_stage(self, tenant_id: UUID, deal_id: UUID, new_stage: str, user_id: UUID) -> Deal:
        """Moves deal to new stage, records stage change activity, recalculates probability."""
        ...

    def get_pipeline_view(self, tenant_id: UUID) -> PipelineView:
        """Returns deals grouped by stage with aggregate values."""
        ...

    def forecast_revenue(self, tenant_id: UUID, months_ahead: int) -> Forecast:
        """AI-assisted revenue forecast based on historical close rates."""
        ...


class AIService:
    """
    Manages all AI operations with provider abstraction.
    Dependencies: AISettings, AISettingsRepository, PromptBuilder
    """

    def summarize_contact(self, tenant_id: UUID, contact_id: UUID) -> AIInsight:
        """Generates a contact summary from activity history using LLM."""
        ...

    def suggest_next_action(self, tenant_id: UUID, deal_id: UUID) -> AIInsight:
        """Analyzes deal context and suggests next best action."""
        ...

    def generate_email(self, context: EmailContext) -> str:
        """Drafts an email based on contact history and intent."""
        ...

    def _get_provider(self) -> LLMProvider:
        """Returns configured provider (OpenAI or Gemini) based on tenant settings."""
        ...


class AuthService:
    """
    Handles authentication, token management, password operations.
    Dependencies: UserRepository, SecurityModule
    """

    def register(self, data: RegisterRequest) -> AuthResult:
        """Creates tenant + user, returns tokens."""
        ...

    def login(self, email: str, password: str) -> AuthResult:
        """Validates credentials, returns tokens, updates last_login_at."""
        ...

    def refresh_token(self, refresh_token: str) -> TokenPair:
        """Validates refresh token, returns new access+refresh pair."""
        ...

    def change_password(self, user_id: UUID, old: str, new: str) -> None:
        """Validates old password, updates hash."""
        ...
```

### Cross-Cutting Concerns in Services

| Concern | How It's Handled |
|---------|------------------|
| **Tenant isolation** | Every service method receives `tenant_id` as first argument. Repository layer enforces it. |
| **Audit logging** | Services call `AuditService.log()` after mutations. Middleware doesn't handle this because audit context (old_values) requires business logic. |
| **AI enrichment** | Services can optionally trigger AI enrichment after create/update via an event bus. This is async to avoid blocking the response. |
| **Validation** | Pydantic schemas handle input validation. Services handle business rule validation (e.g., "can't move deal to closed-won without a value"). |

---

## 7. Repository Layer

### Why a Repository Layer

1. **Single source of truth for queries** — No SQL scattered across services.
2. **Tenant isolation enforcement** — The base repository automatically scopes all queries by `tenant_id`.
3. **Testability** — Mock repositories for service tests. Real repositories for integration tests.
4. **Query optimization** — Complex joins and eager loading are managed in one place.

### Generic Base Repository

```python
# Conceptual structure — NOT implementation code

class BaseRepository[T: Base]:
    """
    Generic CRUD repository with tenant isolation.
    All queries are automatically scoped to the current tenant.
    """

    model: type[T]

    def __init__(self, session: AsyncSession, tenant_id: UUID):
        self.session = session
        self.tenant_id = tenant_id

    async def get_by_id(self, id: UUID) -> T | None:
        """Single record by ID, tenant-scoped."""
        ...

    async def list(
        self,
        filters: dict | None = None,
        order_by: str | None = None,
        limit: int = 25,
        offset: int = 0,
    ) -> list[T]:
        """Paginated list with optional filters. Always tenant-scoped."""
        ...

    async def create(self, data: dict) -> T:
        """Insert and return. Sets tenant_id automatically."""
        ...

    async def update(self, id: UUID, data: dict) -> T | None:
        """Partial update. Returns updated record or None."""
        ...

    async def soft_delete(self, id: UUID) -> bool:
        """Sets deleted_at. Returns success."""
        ...

    async def count(self, filters: dict | None = None) -> int:
        """Count with optional filters, tenant-scoped."""
        ...
```

### Specific Repository Examples

```python
class ContactRepository(BaseRepository[Contact]):
    """Contact-specific queries that go beyond basic CRUD."""

    async def get_with_company(self, contact_id: UUID) -> Contact | None:
        """Eager-loads company relationship."""
        ...

    async def get_by_email(self, email: str) -> Contact | None:
        """Find by email within tenant. For deduplication."""
        ...

    async def get_owner_distribution(self) -> list[dict]:
        """Contact count per owner. For dashboard."""
        ...

    async def get_lifecycle_counts(self) -> dict[str, int]:
        """Contact counts per lifecycle stage. For dashboard."""
        ...


class DealRepository(BaseRepository[Deal]):
    """Deal-specific queries for pipeline and forecasting."""

    async def get_pipeline_view(self) -> dict[str, list[Deal]]:
        """Grouped by stage with value aggregates."""
        ...

    async def get_stage_summary(self) -> list[StageSummary]:
        """Count + total value per stage."""
        ...

    async def get_closed_won_between(self, start: date, end: date) -> list[Deal]:
        """Historical close data for forecasting."""
        ...
```

### Session Management

```python
# FastAPI dependency — NOT implementation code

async def get_db_session(tenant_id: UUID) -> AsyncGenerator[AsyncSession, None]:
    """
    Yields an async database session scoped to the current request.
    The session is committed on success, rolled back on exception.
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

**Why async sessions?** — FastAPI's async nature means we can handle concurrent requests without thread pool exhaustion. SQLAlchemy 2.0+ supports native async via `create_async_engine`.

---

## 8. Authentication Flow

### Architecture

```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│  Client  │─────→│  FastAPI │─────→│  Auth    │─────→│  Redis   │
│  (React) │      │  Gateway │      │  Service │      │  (Token  │
│          │←─────│          │←─────│          │      │   Store) │
└──────────┘      └──────────┘      └──────────┘      └──────────┘
```

### Token Strategy

| Token | Lifetime | Storage | Purpose |
|-------|----------|---------|---------|
| **Access Token** | 15 minutes | Memory (frontend state) | API requests. Short-lived to limit blast radius. |
| **Refresh Token** | 7 days | HttpOnly secure cookie | Obtain new access tokens. Cannot be accessed by JavaScript. |

**Why two tokens?** — Short access tokens minimize damage from token theft. Long refresh tokens maintain UX (no frequent re-login). The refresh token is stored in an HttpOnly cookie, making it immune to XSS.

### JWT Payload

```json
{
  "sub": "user-uuid",
  "tenant": "tenant-uuid",
  "role": "admin|member|viewer",
  "iat": 1721318400,
  "exp": 1721319300,
  "type": "access"
}
```

**Why `tenant` in the JWT?** — Avoids a database lookup on every request to resolve the user's tenant. The tenant_id is validated against the user's record during token refresh, not on every request.

### Flow Diagrams

#### Login Flow

```
1. Client POST /api/v1/auth/login { email, password }
2. AuthService.validate_credentials(email, password)
3. AuthService.create_token_pair(user_id, tenant_id, role)
4. Refresh token → HttpOnly cookie (Set-Cookie)
5. Access token → Response body
6. Client stores access token in memory (Zustand)
```

#### Request Authentication Flow

```
1. Client sends Authorization: Bearer <access_token>
2. FastAPI dependency extracts and validates JWT
3. Claims extracted: user_id, tenant_id, role
4. Request.state populated with user context
5. Service/Repository layer uses tenant_id for query scoping
```

#### Token Refresh Flow

```
1. Access token expires (401 response)
2. Client POST /api/v1/auth/refresh (cookie sent automatically)
3. Refresh token validated against Redis (not expired, not revoked)
4. New token pair generated
5. Old refresh token revoked (rotation)
6. New refresh token → cookie, new access token → body
```

### Role-Based Access Control

| Role | Permissions |
|------|------------|
| **Admin** | Full access. Manage users, billing, settings. |
| **Member** | CRUD on contacts, deals, activities. Read-only on settings. |
| **Viewer** | Read-only access to all resources. Cannot create/edit/delete. |

**Why simple RBAC?** — Small businesses don't need fine-grained permissions (e.g., "can edit deals but not contacts"). Three roles cover 95% of use cases. Complexity scales with the number of roles, and most small businesses have 2-5 users.

---

## 9. AI Integration Architecture

### Design Principles

1. **Provider-agnostic** — Abstract LLM calls behind a provider interface. Switch between OpenAI and Gemini per tenant or per feature.
2. **Graceful degradation** — AI features are optional enhancements. If the AI service is down, the CRM works normally.
3. **Caching** — AI insights are expensive. Cache them with TTLs. Don't re-compute on every page load.
4. **User feedback loop** — Every AI output has an accept/dismiss action. This data trains prompt improvements.

### Provider Abstraction

```
┌─────────────────────────────────────────────────┐
│                  AIService                       │
│                                                  │
│  ┌──────────────────────────────────────────┐   │
│  │            LLMProvider (ABC)              │   │
│  │                                           │   │
│  │  def complete(prompt, **kwargs) -> str   │   │
│  │  def complete_structured(prompt, schema)  │   │
│  └───────────────┬──────────────┬───────────┘   │
│                  │              │                │
│     ┌────────────┴──┐   ┌──────┴────────────┐  │
│     │ OpenAIProvider│   │  GeminiProvider    │  │
│     │  (gpt-4o)     │   │  (gemini-1.5-pro) │  │
│     └───────────────┘   └───────────────────┘  │
└─────────────────────────────────────────────────┘
```

**Why provider abstraction?** — Cost optimization. GPT-4o for complex reasoning, Gemini for summarization (cheaper at scale). Tenant plan can determine which provider is available.

### AI Features and Prompts

| Feature | Input | Output | Provider | TTL |
|---------|-------|--------|----------|-----|
| **Contact Summary** | Contact profile + last 20 activities | Structured summary (3-5 bullets) | GPT-4o | 24h |
| **Next Action Suggestion** | Deal stage, history, contact context | 3 ranked suggestions | GPT-4o | 12h |
| **Churn Risk Analysis** | Activity frequency, deal velocity, response time | Risk score (0-1) + explanation | GPT-4o | 48h |
| **Email Drafting** | Contact context, intent, tone | Draft email text | Either | On-demand |
| **Pipeline Forecast** | Historical close rates, current pipeline | Revenue projection by month | Gemini | 6h |
| **Meeting Notes Summary** | Raw transcript | Structured notes + action items | Gemini | On-demand |

### Prompt Management

```python
# ai_prompt_builder.py — Conceptual structure

class PromptBuilder:
    """
    Centralized prompt construction.
    Prompts are stored as templates with variable interpolation.
    """

    TEMPLATES = {
        "contact_summary": """
            You are a CRM assistant. Summarize this contact for a salesperson.

            Contact: {first_name} {last_name}
            Company: {company_name}
            Lifecycle Stage: {lifecycle_stage}
            Recent Activities:
            {activities_formatted}

            Return a JSON object with:
            - summary: 3-5 bullet points
            - engagement_level: "high" | "medium" | "low"
            - suggested_focus: one paragraph recommendation
        """,
        "next_action": """
            ...
        """,
    }

    def build(self, template_name: str, context: dict) -> str:
        """Renders template with context variables."""
        ...

    def build_structured(self, template_name: str, context: dict, response_schema: dict) -> str:
        """Renders template with structured output instructions."""
        ...
```

**Why centralized prompt management?** — Prompts are the "code" of AI features. They need versioning, testing, and iteration. Scattered f-strings across services make prompt engineering impossible to manage at scale.

### Caching Strategy

```
Request → Check Redis cache (key: ai:{tenant_id}:{entity_type}:{entity_id}:{feature})
  ↓ HIT  → Return cached insight (if not expired)
  ↓ MISS → Call LLM provider
         → Store in Redis (TTL: feature-specific)
         → Store in ai_insights table (for history)
         → Return to client
```

**Why dual caching (Redis + DB)?** — Redis is ephemeral and fast. The DB persists insights for history and audit. If Redis is cleared, insights don't need to be re-computed from scratch.

### Error Handling

| Scenario | Behavior |
|----------|----------|
| LLM provider timeout | Return 503 with `{"detail": "AI service temporarily unavailable"}` |
| LLM rate limit | Return 429 with retry-after header |
| Invalid LLM response (malformed JSON) | Log error, return 500 with generic message |
| Tenant quota exceeded | Return 403 with upgrade prompt |
| Prompt injection detected | Refuse with 400, log for review |

---

## 10. Deployment Architecture

### Platform Choices and Why

| Component | Platform | Rationale |
|-----------|----------|-----------|
| **Frontend** | Vercel | Zero-config React deployment, edge functions, automatic preview branches for PRs, global CDN. |
| **Backend** | Railway | Docker-native, auto-deploy from `main`, built-in PostgreSQL and Redis addons, no YAML hell. |
| **Database** | Railway (PostgreSQL addon) | Co-located with backend for minimal latency. Managed backups. |
| **Cache** | Railway (Redis addon) | Same provider as backend. No cross-cloud networking overhead. |
| **File Storage** | Cloudinary | Image transformation on-the-fly (resize avatars, crop thumbnails). CDN included. Free tier sufficient for small businesses. |

### Deployment Topology

```
┌──────────────────────────────────────────────────────────────────────┐
│                           VERCEL                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  React SPA (Static Build)                                    │   │
│  │  ├── Served from Edge Network (global CDN)                   │   │
│  │  ├── Environment: VITE_API_URL → Railway backend URL        │   │
│  │  └── Preview deployments for every PR                        │   │
│  └──────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
                                   │
                                   │ HTTPS (CORS restricted)
                                   ▼
┌──────────────────────────────────────────────────────────────────────┐
│                          RAILWAY                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  FastAPI Backend (Docker Container)                          │   │
│  │  ├── Runtime: Python 3.12 + Uvicorn + Gunicorn               │   │
│  │  ├── Workers: 2-4 (configurable via env)                     │   │
│  │  ├── Health Check: /health                                   │   │
│  │  └── Auto-deploy from main branch                            │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │ PostgreSQL        │  │ Redis            │  │ (Ephemeral       │  │
│  │ (Managed Addon)   │  │ (Managed Addon)  │  │  Storage)        │  │
│  │                   │  │                  │  │                  │  │
│  │ - 1GB RAM         │  │ - 256MB RAM      │  │ - File uploads   │  │
│  │ - 10GB disk       │  │ - Session store  │  │ → Cloudinary     │  │
│  │ - Auto backups     │  │ - Rate limiters  │  │                  │  │
│  │ - Connection pool  │  │ - AI cache       │  │                  │  │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘
                                   │
                                   │ HTTPS
                                   ▼
┌──────────────────────────────────────────────────────────────────────┐
│                     EXTERNAL SERVICES                                 │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │ OpenAI API       │  │ Google Gemini    │  │ Cloudinary       │  │
│  │ (GPT-4o)         │  │ (Gemini 1.5 Pro) │  │ (Image CDN)      │  │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘
```

### Environment Configuration

```python
# config.py — Uses pydantic-settings for validation

class Settings:
    # Application
    APP_NAME: str = "AI CRM"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Authentication
    SECRET_KEY: str                    # JWT signing key
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_URL: str                  # postgresql+asyncpg://...
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10

    # Redis
    REDIS_URL: str                     # redis://...

    # AI
    OPENAI_API_KEY: str
    GEMINI_API_KEY: str
    AI_DEFAULT_PROVIDER: str = "openai"

    # Cloudinary
    CLOUDINARY_CLOUD_NAME: str
    CLOUDINARY_API_KEY: str
    CLOUDINARY_API_SECRET: str

    # CORS
    CORS_ORIGINS: list[str] = ["https://your-app.vercel.app"]
```

### CI/CD Pipeline

```
PR Opened
  → Vercel: Preview deployment (frontend)
  → GitHub Actions: Lint + Type-check + Unit tests
  → GitHub Actions: Integration tests (spin up test DB via Docker)

Merged to main
  → Vercel: Production deployment (frontend)
  → Railway: Auto-deploy backend (Docker build → deploy)
  → Railway: Run pending Alembic migrations (pre-deploy hook)
  → GitHub Actions: Smoke tests against production
```

### Migration Strategy

```bash
# Railway pre-deploy command
alembic upgrade head

# Railway runs this BEFORE the new container starts serving traffic.
# This ensures migrations complete before the new code tries to use new columns.
```

**Why pre-deploy for migrations?** — If migrations run after deployment, the new code might reference columns that don't exist yet, causing 500 errors. Pre-deploy migrations ensure the schema is ready before the code that uses it.

---

## 11. Key Architectural Decisions

### ADR-001: REST over GraphQL

**Decision:** REST API with versioned endpoints.

**Rationale:** For a CRM with 5-50 users, GraphQL's flexibility is over-engineering. REST is simpler to cache, debug (curl), and reason about. The frontend knows exactly what data it needs per page — there's no dynamic query requirement. If we later need GraphQL for a mobile app, we can add a GraphQL layer that delegates to the same service layer.

### ADR-002: Monorepo over Multi-repo

**Decision:** Single repository containing both frontend and backend.

**Rationale:** A CRM is a cohesive product, not a platform. A monorepo means:
- Shared type definitions (generate TypeScript types from Pydantic schemas)
- Atomic commits (backend + frontend changes in one PR)
- Simpler CI/CD (one pipeline, not two)
- Railway and Vercel both support monorepo natively

### ADR-003: Async SQLAlchemy

**Decision:** Use `asyncpg` + `create_async_engine` for database access.

**Rationale:** FastAPI's async model is wasted if database calls block the event loop. Async SQLAlchemy allows the server to handle other requests while waiting for database I/O. The performance gain is measurable at >50 concurrent connections, which is the target for a multi-tenant SaaS.

### ADR-004: JSONB for Custom Fields

**Decision:** Custom fields stored as JSONB columns on entities, not an EAV (Entity-Attribute-Value) table.

**Rationale:** EAV tables are a normalized design that trades query complexity for flexibility. For a small business CRM where custom fields are primarily for display and filtering (not complex aggregation), JSONB is the pragmatic choice:
- 3x faster reads (no JOINs)
- Native PostgreSQL indexing (GIN)
- Simpler application code
- No migration needed to add fields

### ADR-005: Soft Deletes Everywhere

**Decision:** All entities use `deleted_at` timestamp instead of `DELETE` statements.

**Rationale:**
- **Audit trail** — Deleted data is recoverable for compliance.
- **Referential integrity** — Foreign keys to soft-deleted records still work.
- **Undo functionality** — Users can "restore" accidentally deleted records.
- **Data analytics** — Historical data is preserved for AI model training.

### ADR-006: Server-Side Pagination with Cursor

**Decision:** Cursor-based pagination (`?cursor=<uuid>&limit=25`) instead of offset-based.

**Rationale:** Offset pagination (`?page=3&limit=25`) breaks when records are inserted or deleted between page requests (items shift). Cursor pagination using the record's UUID (or `created_at`) provides stable, consistent pagination regardless of data changes. The tradeoff: no random page jumping, but for a CRM, users rarely need "page 47."

### ADR-007: JWT in Memory, Not LocalStorage

**Decision:** Access tokens stored in JavaScript memory (Zustand state), refresh tokens in HttpOnly cookies.

**Rationale:** `localStorage` is accessible to any JavaScript on the page, making it vulnerable to XSS attacks. Memory storage means the token is lost on page refresh, but the refresh token (in a secure cookie) immediately provides a new access token. This is the industry-standard compromise between security and UX.

### ADR-008: Provider-Agnostic AI

**Decision:** Abstract LLM providers behind a common interface with runtime selection.

**Rationale:**
- **Cost optimization** — Different providers have different pricing models. Route cheap tasks to cheap providers.
- **Reliability** — If OpenAI is down, fall back to Gemini.
- **Negotiation leverage** — Not locked into one vendor.
- **Feature parity** — Some models are better at certain tasks (Gemini for long context, GPT-4o for structured output).

---

*End of Architecture Document*
