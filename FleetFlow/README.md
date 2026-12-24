<div align="center">

# 🚛 FleetFlow

### Truck Management Web App

**Dispatch · Fleet Tracking · Cost Analytics — all in one dashboard**

[![CI](https://github.com/fazilashoukatcloudops-tech/Devops-Cloud-Lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/fazilashoukatcloudops-tech/Devops-Cloud-Lab/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](#-license)

</div>

---

## 📖 Overview

**FleetFlow** is a full-stack truck management web app built for transport companies. It brings **dispatching**, **fleet tracking**, and **cost analytics** into a single dashboard.

**The problem:** Transport companies juggle dispatch assignments, truck status, and expense tracking across Excel files and chat groups. There is no single source of truth.

**The solution:** One dashboard with clean status workflows, live KPIs, and per-trip margin visibility.

---

## ✨ Features

### 🚛 Module 1 · Fleet & Tracking
- **Dashboard** — 4 KPI cards, active container hero, weekly trips chart, recent trips table
- **Trucks** — list with search + status filter, add new, detail page with current trip
- **Drivers** — list + add new with license tracking

### 📦 Module 2 · Dispatch & Trips
- **Trips Board** — 4-column Kanban (Pending → Assigned → In Transit → Delivered)
- **New Trip** — route, container, revenue, available-only truck + driver dropdowns
- **Status updates** — HTMX-powered, no page reload
- **Trip detail** — full timeline of every status change
- **Auto-sync** — truck/driver status updates automatically

### 💰 Module 3 · Costs & Analytics
- **Costs dashboard** — 3 KPIs + bar + line charts
- **Expenses** — fuel / toll / maintenance, linked to truck and trip
- **Margin report** — per-trip revenue minus cost = profit %
- **CSV export** — download all expenses

### 🔐 Auth & Security
- Session-based login with Flask-Login
- Global before_request route protection
- Password hashing (Werkzeug)
- CSRF protection on every form (Flask-WTF)
---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Flask 3.1 (Blueprints) |
| **Database** | PostgreSQL 16 (local: SQLite) |
| **ORM** | SQLAlchemy + Flask-Migrate |
| **Auth** | Flask-Login + Flask-WTF |
| **Frontend** | Jinja2 + Tailwind CSS |
| **Interactivity** | HTMX + Chart.js |
| **Server** | Gunicorn |
| **Container** | Docker (multi-stage) + Compose |
| **Testing** | pytest + ruff |
| **CI/CD** | GitHub Actions |
| **Cloud (target)** | Google Cloud Run |

---

## 🚀 Quick Start

### Option A — Docker Compose (recommended)

    git clone https://github.com/fazilashoukatcloudops-tech/Devops-Cloud-Lab.git
    cd Devops-Cloud-Lab/FleetFlow

    docker compose -f docker/docker-compose.yml up -d --build
    docker compose -f docker/docker-compose.yml exec web flask --app run db upgrade
    docker compose -f docker/docker-compose.yml exec web python seed.py

Open **http://localhost:8000** — login `admin / admin123`.

### Option B — Local Python (SQLite)

    cd FleetFlow
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    flask --app run db upgrade
    python seed.py
    python run.py

### Demo credentials

| Username | Password |
|---|---|
| admin | admin123 |

---

## 🧪 Testing

    ruff check .
    pytest

**Current:** 10 passed, All checks passed — running in GitHub Actions on every push to `main`.

---

## 📁 Project Structure

    FleetFlow/
    ├── app/
    │   ├── __init__.py       App factory, blueprint registration, auth gate
    │   ├── config.py         Env-driven config
    │   ├── extensions.py     db, migrate, csrf, login_manager
    │   ├── models.py         User, Truck, Driver, Trip, TripEvent, Expense
    │   ├── auth/             /login, /logout
    │   ├── fleet/            Dashboard, trucks, drivers
    │   ├── dispatch/         Trips board, status workflow
    │   ├── costs/            Expenses, reports, CSV export
    │   └── templates/        Jinja2 templates
    ├── tests/                pytest — 10 tests
    ├── docker/               Dockerfile, docker-compose.yml
    ├── migrations/           Alembic migrations
    ├── seed.py               Demo data seeder
    ├── run.py                Entry point
    └── pyproject.toml        pytest + ruff config

---

## 🔍 AWS SCP Blocker — Case Study

While deploying FleetFlow to AWS ECS Fargate + RDS, I hit an Organization Service Control Policy (SCP) that explicitly denied all compute services in the member account.

### Diagnosis

Ran `aws iam simulate-principal-policy` with read-only probes across 12 services and 2 regions (ap-south-1, us-east-1).

| Action | Result |
|---|---|
| lightsail:CreateInstances | explicitDeny |
| ec2:DescribeInstances | explicitDeny |
| iam:CreateRole | allowed |
| s3api:ListBuckets (us-east-1) | allowed |

### Key learning

**IAM grants permissions, SCP caps them.** Even with AdministratorAccess, an SCP Deny overrides everything — including the root user. No compute service was allowed, so I documented the full deployment plan and pivoted to Google Cloud Run.

---

## 🧰 LocalStack — AWS Practice Without an AWS Account

Practiced the same service calls locally with LocalStack 4.4.0 (free community edition):

| Service | What I did |
|---|---|
| S3 | Created bucket, uploaded + listed objects |
| IAM | Users, roles with trust policies |
| SSM Parameter Store | SecureString for DATABASE_URL |
| CloudWatch Logs | Log group, stream, put + get events |
| Lambda | Python 3.12 function, zip deploy, invoke |
| Lambda Function URL | Public HTTPS endpoint, curl 200 |

---

## 🗺 Roadmap

- [x] Full-stack Flask app (3 modules + auth)
- [x] PostgreSQL schema + migrations + seed
- [x] Docker (multi-stage, non-root, Gunicorn)
- [x] GitHub Actions CI (ruff + pytest)
- [x] AWS SCP diagnosis + simulation evidence
- [x] LocalStack practice (S3, IAM, SSM, Logs, Lambda, Function URL)
- [ ] Live deployment — Google Cloud Run (in progress)
- [ ] Custom domain + HTTPS
- [ ] Terraform IaC for the AWS deployment plan

---

## 📄 License

Distributed under the MIT License.
