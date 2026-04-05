# Finance Dashboard API

Backend service for a finance dashboard: user accounts with roles, financial transaction records (with soft delete), and aggregated dashboard metrics. Built for clarity and straightforward deployment (SQLite locally, PostgreSQL in production).

👨‍💻 **Author:** Vinay Goswami

---

## 🚀 Tech Stack

| Layer      | Choice                             |
| ---------- | ---------------------------------- |
| API        | FastAPI (async route handlers)     |
| Server     | Uvicorn                            |
| Validation | Pydantic v2                        |
| ORM        | SQLAlchemy 2.x (async)             |
| Migrations | Alembic (async online migrations)  |
| Auth       | JWT (`python-jose`), Bearer tokens |
| Passwords  | bcrypt                             |
| Database   | SQLite (dev) / PostgreSQL (prod)   |

---

## 📁 Project Structure

* `app/main.py` — FastAPI app, CORS, global exception handlers
* `app/core/` — settings, JWT helpers, auth dependencies
* `app/db/` — database engine & session
* `app/models/` — SQLAlchemy models (`User`, `FinancialRecord`)
* `app/schemas/` — request/response schemas
* `app/services/` — business logic
* `app/api/v1/routes/` — API routes
* `app/middlewares/` — role-based access control
* `alembic/` — database migrations
* `scripts/seed.py` — seed data

---

## ⚙️ Local Setup

### 1. Clone the repo

```bash
git clone https://github.com/Vinayg24/Finance-Dashboard-API.git
cd Finance-Dashboard-API
```

### 2. Create virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup environment variables

Create `.env` file:

```env
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite+aiosqlite:///./finance.db
```

---

### 5. Run migrations

```bash
alembic upgrade head
```

---

### 6. Seed database (optional)

```bash
python scripts/seed.py
```

---

### 7. Run server

```bash
uvicorn app.main:app --reload
```

👉 API Docs: http://localhost:8000/docs

---

## 🔐 Authentication

* JWT-based authentication
* Use header:

```http
Authorization: Bearer <token>
```

---

## 📡 API Endpoints

### Auth

* `POST /api/v1/auth/register`
* `POST /api/v1/auth/login`

### Users (Admin only)

* `GET /api/v1/users`
* `PATCH /api/v1/users/{id}`

### Records

* `GET /api/v1/records`
* `POST /api/v1/records`
* `GET /api/v1/records/{id}`
* `PUT /api/v1/records/{id}`
* `DELETE /api/v1/records/{id}` (soft delete)

### Dashboard

* `GET /api/v1/dashboard/summary`
* `GET /api/v1/dashboard/category-breakdown`
* `GET /api/v1/dashboard/monthly-trends`
* `GET /api/v1/dashboard/recent-transactions`

---

## 👥 Role Permissions

| Feature          | Viewer | Analyst | Admin |
| ---------------- | ------ | ------- | ----- |
| View records     | ✅      | ✅       | ✅     |
| Filter records   | ❌      | ✅       | ✅     |
| Manage users     | ❌      | ❌       | ✅     |
| CRUD records     | ❌      | ❌       | ✅     |
| Dashboard access | ✅      | ✅       | ✅     |

---

## 🧠 Key Features

* ✅ Role-Based Access Control (RBAC)
* ✅ JWT Authentication
* ✅ Async FastAPI + SQLAlchemy
* ✅ Soft Delete Support
* ✅ Pagination & Filtering
* ✅ Aggregated Dashboard Metrics
* ✅ Clean Architecture (Services Layer)
* ✅ Production-ready structure

---

## ⚠️ Known Tradeoffs

* No refresh tokens (only access tokens)
* Validation returns `400` instead of `422`
* Single-tenant design (not user-specific data isolation)

---

## 📌 Future Improvements

* Add refresh tokens
* Multi-tenant support
* Docker support
* CI/CD pipeline
* Frontend integration

---

## 👨‍💻 About the Author

Hi, I'm **Vinay Goswami**, a backend developer focused on building scalable APIs using FastAPI and modern Python tools.

This project demonstrates:

* Clean backend architecture
* Secure authentication system
* Real-world API design

---

## 📄 License

MIT License © 2026 Vinay Goswami

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files to deal in the Software
without restriction.

---

⭐ If you like this project, consider giving it a star on GitHub!
