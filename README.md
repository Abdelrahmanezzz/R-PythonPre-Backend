```
# library management system – backend

backend api built with fastapi, sql server, and redis.

## features

- jwt authentication
- role-based authorization (admin / member)
- books crud (admin managed)
- borrow and return system
- borrow limit enforcement
- prevent double borrowing
- redis caching (cache-aside pattern)
- logging system
- monitoring endpoints (/health, /stats)

---

## requirements

- python 3.11+
- sql server express
- sql server management studio (optional but recommended)
- odbc driver 17 for sql server
- redis server running locally

---

## setup instructions

### 1. clone repository

```

git clone <repository-url>
cd library-management-system

```

### 2. create virtual environment

```

python -m venv venv
venv\Scripts\activate

```

### 3. install dependencies

```

pip install -r requirements.txt

```

### 4. create database

open sql server management studio and create a database named:

```

library_db

```

### 5. configure environment variables

create a file in the project root:

```

.env

```

example:

```

DATABASE_URL=mssql+pyodbc://@YOUR_MACHINE_NAME\SQLEXPRESS/library_db?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes&TrustServerCertificate=yes
SECRET_KEY=replace_with_random_string
REDIS_HOST=localhost
REDIS_PORT=6379

```

replace `YOUR_MACHINE_NAME` with your actual sql server instance.

### 6. run application

```

uvicorn app.main:app --reload

```

open:

```

<http://127.0.0.1:8000/docs>

```

---

## authentication flow

1. register user via `/auth/register`
2. login via `/auth/login`
3. copy access_token
4. click "authorize" in swagger
5. paste token (without the word bearer)
6. access protected routes

---

## roles

- member:
  - borrow books
  - return books
  - view personal history

- admin:
  - create books
  - update books
  - delete books
  - view all borrow records

---

## monitoring endpoints

- `/health` – checks database connectivity
- `/stats` – shows request metrics

---

## redis caching

- get all books is cached
- get book by id is cached
- cache invalidated on create, update, delete

---

## project structure

```

library-management-system
├─ app
│ ├─ cache
│ │ └─ redis_client.py
│ ├─ core
│ │ ├─ dependencies.py
│ │ ├─ logger.py
│ │ ├─ middleware.py
│ │ └─ security.py
│ ├─ database
│ │ └─ session.py
│ ├─ main.py
│ ├─ models
│ │ ├─ book.py
│ │ ├─ borrow_record.py
│ │ └─ user.py
│ ├─ monitoring
│ │ └─ metrics.py
│ ├─ routers
│ │ ├─ auth.py
│ │ ├─ books.py
│ │ └─ borrow.py
│ └─ schemas
│ ├─ book.py
│ ├─ borrow.py
│ └─ user.py
├─ README.md
└─ requirements.txt

```

---

## notes

- do not commit `.env`
- do not commit `venv`
- redis must be running before starting the app
- sql server instance must match the connection string
```
