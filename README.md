# Healthcare Dashboard

A full-stack healthcare messaging platform with compliance policy enforcement, physician management, and message classification.

## Architecture Overview

The Healthcare Dashboard is built with a modern, asynchronous architecture:

- **Backend**: Python FastAPI for request handling
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Frontend**: React with Vite for rapid development
- **Authentication**: HTTP Basic Auth with password hashing
- **Container Orchestration**: Docker and Docker Compose for dev, test, and deployment environments

## Setup Instructions

### Prerequisites

- Docker and Docker Compose (or Python 3.10+, Node.js 18+, PostgreSQL 15)
- macOS, Linux, or Windows with WSL2

### Quick Start with Docker Compose

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd Healthcare-Dashboard
   ```

2. **Start services**
   ```bash
   docker-compose up --build
   ```

   This will:
   - Start PostgreSQL database on port 5432
   - Build and start FastAPI backend on port 8000
   - Build and start React frontend on port 5173
   - Automatically create default user: `admin` / `changeme`
   - Load sample data from CSV files

3. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - Default credentials: `admin` / `changeme`

### Local Development Setup

#### Backend

1. **Create virtual environment**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database URL and settings
   ```

4. **Start the server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

#### Frontend

1. **Install dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Start dev server**
   ```bash
   npm run dev
   ```

   Frontend will be available at http://localhost:5173

### Database Setup

The database is automatically initialized in Docker via the `bootstrap.sh` script which:

1. Waits for PostgreSQL to be healthy
2. Creates tables via SQLAlchemy metadata
3. Clears existing data
4. Loads CSV data from `backend/example_data/`
5. Creates a default user (if `DEFAULT_USER`/`DEFAULT_PASSWORD` env vars provided)

For local development, manually run:

```bash
cd backend
python scripts/init_db.py
python scripts/create_user.py --username admin --password mypassword
```

## API Endpoints

All endpoints require HTTP Basic Authentication.

### Authentication

Pass credentials via the `Authorization` header:

```bash
curl -u 'username:password' http://localhost:8001/physicians
```

Or using the `Authorization` header directly:

```bash
AUTH=$(printf '%s' 'username:password' | base64)
```bash
curl -u 'username:password' http://localhost:8000/physicians
```
### Physicians

#### GET `/physicians`

Query physicians by state and/or specialty.
curl -H "Authorization: Basic $AUTH" http://localhost:8000/physicians
**Query Parameters:**
- `state` (optional): State code (e.g., `CA`, `NY`)
- `specialty` (optional): Medical specialty (e.g., `Cardiology`)

**Example:**
```bash
curl -u admin:changeme 'http://localhost:8001/physicians?state=NJ&specialty=Oncology'
```

**Response:**
```json
[
   {
      "physician_id":102,
      "npi":1654571517,
      "first_name":"Casey",
      "last_name":"Garcia",
      "specialty":"Oncology",
      "state":"NJ",
      "consent_opt_in":false,
      "preferred_channel":"voice"
   }
]
```

### Messages

#### GET `/messages`

Search messages by physician, date range, or both.

**Query Parameters:**
- `physician_id` (optional): Filter by physician ID
- `start_date` (optional): Start date (ISO 8601 format: `2025-07-01T00:00:00Z`)
- `end_date` (optional): End date (ISO 8601 format: `2025-07-31T23:59:59Z`)

**Example:**
```bash
curl -u admin:changeme 'http://localhost:8000/messages?physician_id=102&start_date=2025-07-01T00:00:00Z&end_date=2025-07-31T23:59:59Z'
```

**Response:**
```json
[
   {
      "message_id":10096,
      "physician_id":102,
      "channel":"sms",
      "direction":"outbound",
      "timestamp":"2025-07-30T02:38:32Z",
      "message_text":"Question about reimbursement and prior auth forms",
      "campaign_id":"CMP-98",
      "topic":"reimbursement",
      "compliance_tag":"allowed",
      "sentiment":"positive",
      "delivery_status":"delivered",
      "response_latency_sec":null
   }
]
```

### Classification

#### POST `/classify/{message_id}`

Apply compliance policies to a message and return triggered rules.

**Path Parameters:**
- `message_id`: Message ID to classify

**Example:**
```bash
curl -u admin:changeme -X POST 'http://localhost:8001/classify/10092'
```

**Response:**
```json
{
   "status":"Policies Applied",
   "message_id":10092,
   "triggered_rules":
   [
      "Samples request needs rep follow-up"
   ]
}
```

## Project Structure

```
Healthcare-Dashboard/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, routes, middleware
│   │   ├── auth.py              # Authentication helpers
│   │   ├── crud.py              # Database operations
│   │   ├── database.py          # SQLAlchemy setup
│   │   ├── models.py            # Table definitions
│   │   ├── schemas.py           # Pydantic models
│   │   ├── policies.py          # Compliance policy engine
│   │   └── csv_loader.py        # CSV import utility
│   ├── scripts/
│   │   ├── bootstrap.sh         # Container startup orchestration
│   │   ├── init_db.py           # Database initialization
│   │   └── create_user.py       # User creation CLI
│   ├── example_data/            # Sample CSV files
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Main React component
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.js
│   └── Dockerfile
├── docker-compose.yml           # Docker Compose configuration
└── README.md
```
## Environment Variables

### Backend (`.env`)

```env
# Database connection (required)
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/healthcare

# CORS origins (comma-separated, or "*" for all)
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Compliance policies file path
COMPLIANCE_POLICIES_PATH=./example_data/compliance_policies.json

# Default user creation (optional, for containers)
DEFAULT_USER=admin
DEFAULT_PASSWORD=changeme
```

### Frontend

Set via Docker environment or `.env`:

```env
VITE_API_BASE=http://localhost:8001
VITE_API_USER=admin
VITE_API_PASSWORD=changeme
```

## Testing

Run the test suite:

```bash
# Using Docker Compose (includes DB, backend, frontend)
docker-compose up

# Using pytest locally
cd backend
pytest
```