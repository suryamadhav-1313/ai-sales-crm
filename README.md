# AI CRM

Enterprise-grade AI-powered CRM for Small Businesses.

## Tech Stack

- **Frontend:** React 19, Vite, TypeScript, Tailwind CSS
- **Backend:** Python 3.13, FastAPI (async), SQLAlchemy 2.0, asyncpg
- **Database:** PostgreSQL (Neon), Redis
- **AI:** OpenAI GPT-4o, Google Gemini
- **Storage:** Cloudinary
- **Deployment:** Vercel (frontend), Railway (backend), Neon (database)

## Project Structure

```
crm/
├── frontend/          # React SPA
├── backend/           # FastAPI backend
├── docker/            # Dockerfiles
├── .github/workflows/ # CI/CD
├── docker-compose.yml # Local development
└── railway.toml       # Railway deployment
```

## Quick Start

### Prerequisites

- Python 3.13+
- Node.js 20+
- Docker & Docker Compose

### Local Development

1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd crm
   ```

2. Copy environment files:
   ```bash
   cp .env.example backend/.env
   ```

3. Start services:
   ```bash
   docker-compose up -d
   ```

4. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

5. Run migrations:
   ```bash
   alembic upgrade head
   ```

6. Start backend:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. Install frontend dependencies:
   ```bash
   cd ../frontend
   npm install
   ```

8. Start frontend:
   ```bash
   npm run dev
   ```

9. Open http://localhost:5173

## Development

### Backend

- Run tests: `cd backend && pytest`
- Lint: `cd backend && ruff check .`
- Format: `cd backend && ruff format .`
- Type check: `cd backend && mypy app`

### Frontend

- Lint: `cd frontend && npm run lint`
- Type check: `cd frontend && npm run type-check`
- Build: `cd frontend && npm run build`

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Deployment

- **Frontend:** Vercel (auto-deploy from main)
- **Backend:** Railway (auto-deploy from main)
- **Database:** Neon PostgreSQL

## Environment Variables

See `.env.example` for all required environment variables.

## License

MIT
