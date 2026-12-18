# FasalIQ Database Schema (11 Tables)

Managed by **SQLAlchemy 2.0** (`backend/app/models/`) and **Alembic** (`backend/alembic/versions/0001_initial_schema.py`).

| # | Table | Purpose |
|---|---|---|
| 1 | `users` | Auth accounts with `hashed_password`, `role` (`farmer`/`admin`), `is_active` |
| 2 | `farmer_profiles` | Extended farmer details (phone, village, district, state, experience, practice) |
| 3 | `farm_details` | Registered farm plots (acreage, soil type, pH, water, irrigation, budget) |
| 4 | `crops` | Master crop catalog (seasons, soils, pH range, water, yield, cost, baseline price, sustainability) |
| 5 | `markets` | APMC / wholesale agricultural markets with district & state |
| 6 | `market_prices` | Historical min, max, modal prices (₹/quintal), demand index, source label |
| 7 | `market_arrivals` | Historical arrival tonnes, estimated demand tonnes, supply pressure ratio |
| 8 | `crop_recommendations` | Saved top-5 AI crop recommendation runs with JSON breakdown & disclaimer |
| 9 | `profit_calculations` | Saved profit calculator records with expense breakdown, ROI & profit/acre |
| 10 | `datasets` | CSV upload tracking (filename, row count, imported/skipped counts, status) |
| 11 | `audit_logs` | Security and admin action audit trail |
