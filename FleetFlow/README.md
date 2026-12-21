[![CI](https://github.com/fazilashoukatcloudops-tech/Devops-Cloud-Lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/fazilashoukatcloudops-tech/Devops-Cloud-Lab/actions/workflows/ci.yml)

# FleetFlow

Truck Management Web App — Flask + PostgreSQL + Docker + AWS.

## Local run

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python run.py

## Routes (skeleton)

- GET /health
- GET /              -> Dashboard (fleet)
- GET /trucks        -> Trucks list (fleet)
- GET /drivers       -> Drivers list (fleet)
- GET /login         -> Auth
- GET /trips/        -> Trips board (dispatch)
- GET /trips/new     -> New trip (dispatch)
- GET /costs/        -> Costs (costs)
- GET /costs/new     -> New expense (costs)
- GET /costs/report  -> Margin report (costs)
