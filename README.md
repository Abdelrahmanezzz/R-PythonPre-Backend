# library management system

backend api built with fastapi, sql server, and redis.

[![python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![fastapi](https://img.shields.io/badge/fastapi-0.136.1-green.svg)](https://fastapi.tiangolo.com)
[![license](https://img.shields.io/badge/license-mit-yellow.svg)](LICENSE)

---

## quick start

```bash
# clone and setup
git clone <repository-url>
cd library-management-system
python -m venv venv && venv\scripts\activate
pip install -r requirements.txt

# configure environment
copy .env.example .env
# edit .env with your sql server instance name

# start services
redis-server  # ensure redis is running
uvicorn app.main:app --reload

# open api docs
http://127.0.0.1:8000/docs
```

---

## features

### authentication & authorization
- jwt token generation and validation
- password hashing with bcrypt
- role-based access control (admin / member)
- protected route enforcement

### books management (admin)
- create, read, update, delete books
- isbn uniqueness validation
- available_copies tracking
- prevent deletion of borrowed books

### borrow system (business logic)
- borrow available books only
- prevent double borrowing of same book
- enforce max 3 books per user limit
- return books with availability restoration
- personal borrowing history
- admin view of all borrow records

### performance & caching
- redis cache-aside pattern for book queries
- automatic cache invalidation on mutations
- configurable ttl for cached responses

### observability
- structured logging with multiple handlers
- request/response logging middleware
- /health endpoint for database connectivity
- /stats endpoint for request metrics and error rates

---

## requirements

### development
- python 3.11+
- pip package manager
- virtual environment support

### database
- sql server express 2022 (or compatible)
- odbc driver 18 for sql server
- sql server management studio (optional, for manual db management)

### caching
- redis server (localhost:6379 default)

### docker (optional)
- docker desktop for windows
- docker compose v2+

---

## environment variables

create `.env` in project root:

| variable | description | example |
|----------|-------------|---------|
| `DATABASE_URL` | sql server connection string | `mssql+pyodbc://@DESKTOP-XXX\SQLEXPRESS/library_db?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes` |
| `SECRET_KEY` | jwt signing secret (min 32 chars) | `your-secret-key-here` |
| `REDIS_HOST` | redis server hostname | `localhost` |
| `REDIS_PORT` | redis server port | `6379` |
| `TEST_DATABASE_URL` | test database connection (for pytest) | `mssql+pyodbc://@.../library_db_test?...` |

---

## setup instructions

### 1. clone repository
```bash
git clone <repository-url>
cd library-management-system
```

### 2. create virtual environment
```bash
python -m venv venv
venv\scripts\activate
```

### 3. install dependencies
```bash
pip install -r requirements.txt
```

### 4. create database
open sql server management studio:
```sql
create database library_db;
```

### 5. configure environment
```bash
copy .env.example .env
```
edit `.env`:
- replace `YOUR_MACHINE_NAME` with your sql server instance
- generate a random `SECRET_KEY` (use `python -c "import secrets; print(secrets.token_urlsafe(32))"`)

### 6. start redis
ensure redis is running:
```bash
redis-server
# or via docker: docker run -d -p 6379:6379 redis:7
```

### 7. run application
```bash
uvicorn app.main:app --reload
```

### 8. verify
open `http://127.0.0.1:8000/health` → should return `{"status":"healthy"}`

---

## docker setup (optional)

### build and run
```bash
docker compose up --build
```

### run tests in container
```bash
docker compose exec backend pytest -v
```

### view logs
```bash
docker compose logs -f backend
```

### stop services
```bash
docker compose down
```

> note: docker setup uses `msodbcsql18` driver and connects services via internal network (`db`, `redis` hostnames).

---

## api documentation

### base url
```
http://127.0.0.1:8000
```

### interactive docs
```
http://127.0.0.1:8000/docs
```

### endpoints overview

#### authentication
| method | endpoint | auth | description |
|--------|----------|------|-------------|
| post | `/auth/register` | none | register new user (role: member) |
| post | `/auth/login` | none | login and receive jwt token |

#### books (admin only for write)
| method | endpoint | auth | description |
|--------|----------|------|-------------|
| get | `/books` | none | list all books (cached) |
| get | `/books/{id}` | none | get book by id (cached) |
| post | `/books` | admin | create new book |
| put | `/books/{id}` | admin | update book details |
| delete | `/books/{id}` | admin | delete book (if not borrowed) |

#### borrow system
| method | endpoint | auth | description |
|--------|----------|------|-------------|
| post | `/borrow/{book_id}` | member | borrow available book |
| post | `/borrow/return/{book_id}` | member | return borrowed book |
| get | `/borrow/my-history` | member | view personal borrow history |
| get | `/borrow/all` | admin | view all borrow records |

#### monitoring
| method | endpoint | auth | description |
|--------|----------|------|-------------|
| get | `/health` | none | database connectivity check |
| get | `/stats` | none | request metrics and error rates |

---

## authentication flow

1. **register** (optional for testing):
   ```bash
   post /auth/register
   {
     "username": "testuser",
     "email": "test@example.com",
     "password": "securepass123"
   }
   ```

2. **login** to get token:
   ```bash
   post /auth/login
   {
     "username": "testuser",
     "password": "securepass123"
   }
   # response: { "access_token": "eyJ...", "token_type": "bearer" }
   ```

3. **authorize in swagger**:
   - click 🔒 authorize button in `/docs`
   - paste: `Bearer eyJ...` (include `Bearer ` prefix)
   - click authorize, then close

4. **call protected endpoints**:
   - endpoints with 🔒 icon now accept your token

---

## roles and permissions

### member
- ✅ borrow available books
- ✅ return borrowed books
- ✅ view personal borrowing history
- ❌ create/update/delete books
- ❌ view other users' borrow records

### admin
- ✅ all member permissions
- ✅ create, update, delete books
- ✅ view all borrow records across users
- ✅ manage system-wide data

> to promote a user to admin: update `role` field in `users` table via ssms or add admin registration endpoint.

---

## redis caching

### cached endpoints
- `get /books` → cache key: `books:all`
- `get /books/{id}` → cache key: `book:{id}`

### cache behavior
- **hit**: returns cached json (sub-ms response)
- **miss**: queries database, caches result, returns data
- **invalidation**: automatic on create/update/delete of books

### configuration
```env
REDIS_HOST=localhost
REDIS_PORT=6379
# cache ttl is hardcoded to 180 seconds in books.py
```

---

## logging

### log files
- `logs/app.log` → info and above
- `logs/errors.log` → errors only

### log format
```
2026-05-01 10:30:00 | INFO     | library.books | book created id=5
```

### logged events
- authentication attempts (success/failure)
- crud operations on books
- borrow/return actions
- request method, path, status, duration (via middleware)

---

## testing

### run full test suite
```bash
pytest -v
```

### run specific test file
```bash
pytest tests/test_auth.py -v
```

### test coverage
```bash
pytest --cov=app --cov-report=term-missing
```

### test structure
```
tests/
├─ conftest.py      # test database setup, fixtures
├─ test_auth.py     # register, login, token validation
├─ test_books.py    # crud, role enforcement, isbn validation
└─ test_borrow.py   # borrow limits, return logic, edge cases
```

### test database
tests use isolated `library_db_test` database defined in `TEST_DATABASE_URL`.
tables are created before tests and dropped after.

---

## project structure

```
library-management-system/
├─ app/
│  ├─ cache/
│  │  └─ redis_client.py       # redis connection + health check
│  ├─ core/
│  │  ├─ dependencies.py       # jwt auth dependencies (get_current_user)
│  │  ├─ logger.py             # structured logging setup
│  │  ├─ middleware.py         # request logging middleware
│  │  └─ security.py           # password hashing, jwt encode/decode
│  ├─ database/
│  │  └─ session.py            # sqlalchemy engine, session, get_db
│  ├─ models/
│  │  ├─ book.py               # sqlalchemy book model
│  │  ├─ borrow_record.py      # borrow record model
│  │  └─ user.py               # user model with role field
│  ├─ monitoring/
│  │  └─ metrics.py            # request counters, uptime, error rate
│  ├─ routers/
│  │  ├─ auth.py               # /auth/register, /auth/login
│  │  ├─ books.py              # books crud with caching
│  │  └─ borrow.py             # borrow/return logic + history
│  ├─ schemas/
│  │  ├─ book.py               # pydantic schemas for books
│  │  ├─ borrow.py             # pydantic schemas for borrow records
│  │  └─ user.py               # pydantic schemas for users
│  └─ main.py                  # fastapi app, router inclusion, startup
├─ logs/                       # auto-created, contains app.log, errors.log
├─ tests/
│  ├─ conftest.py              # pytest fixtures, test db setup
│  ├─ test_auth.py             # authentication tests
│  ├─ test_books.py            # books crud tests
│  └─ test_borrow.py           # borrow logic tests
├─ .env.example                # environment template (safe to commit)
├─ .gitignore                  # excludes venv/, logs/, .env, __pycache__/
├─ docker-compose.yml          # orchestrates backend + sql server + redis
├─ Dockerfile                  # containerizes fastapi backend
├─ init-db.sql                 # optional: auto-create library_db on first run
├─ pytest.ini                  # pytest configuration
├─ README.md                   # this file
└─ requirements.txt            # python dependencies
```

---

## troubleshooting

| issue | likely cause | solution |
|-------|-------------|----------|
| `pyodbc driver not found` | missing odbc driver 18 | install from [microsoft download](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server) |
| `redis connection refused` | redis not running | start redis: `redis-server` or via docker |
| `database connection failed` | wrong instance name or driver | verify `DATABASE_URL` matches your sql server instance; ensure `TrustServerCertificate=yes` |
| `401 unauthorized` | missing or invalid token | include `Bearer ` prefix in authorization header; check token expiration |
| `403 forbidden` | insufficient role | ensure user has `admin` role for admin-only endpoints |
| `cache not invalidating` | redis not reachable | check redis connection; verify cache keys are being deleted on mutations |
| tests fail with `TEST_DATABASE_URL not set` | missing test env var | add `TEST_DATABASE_URL` to `.env` pointing to `library_db_test` |

---

## angular frontend (coming soon)

frontend development is in progress. when ready:

```bash
cd frontend
npm install
npm run start
```

frontend will connect to backend at `http://localhost:8000`.

> ensure backend is running and cors is configured if frontend runs on different port.

---

## contributing

### branch strategy
```
main          → production-ready code
develop       → integration branch for features
feature/*     → individual feature development (e.g., feature/auth, feature/borrow)
```

### workflow
1. create feature branch from `develop`
2. implement changes with tests
3. run `pytest` locally
4. submit pull request to `develop`
5. code review + merge

### commit conventions
```
feat: add new borrow limit validation
fix: resolve cache invalidation race condition
docs: update readme with docker instructions
test: add edge case tests for double borrow prevention
```

### code style
- follow existing patterns in routers, models, schemas
- use type hints for function parameters and returns
- log important events with appropriate level (info/warning/error)
- validate input with pydantic schemas

---

## license

this project is for educational purposes as part of a university course.
"# R-PythonPre-Backend" 
