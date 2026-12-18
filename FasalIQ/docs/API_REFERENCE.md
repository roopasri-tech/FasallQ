# FasalIQ API Reference Summary

Full interactive OpenAPI / Swagger UI is served at `/docs` (e.g., `http://localhost:8000/docs`).

## Endpoints

| Group | Method | Path | Auth | Description |
|---|---|---|---|---|
| Health | GET | `/api/health` | Public | DB, app & ML model health check |
| Auth | POST | `/api/auth/register` | Public | Register farmer account |
| Auth | POST | `/api/auth/login` | Public | Farmer/admin login |
| Auth | POST | `/api/auth/admin/login` | Public | Admin-only login |
| Auth | GET | `/api/auth/me` | Bearer | Current user details |
| Farmers | GET/PUT | `/api/farmers/profile` | Bearer | View/update profile |
| Farmers | GET | `/api/farmers/dashboard-stats` | Bearer | Dashboard KPIs |
| Farmers | GET/POST/PUT/DELETE | `/api/farmers/farms` | Bearer | Farm plot CRUD |
| Crops | GET | `/api/crops` | Public | List/filter crops |
| Crops | POST/PUT/DELETE | `/api/crops` | Admin | Manage crop catalog |
| Markets | GET | `/api/markets` | Public | List markets |
| Markets | GET | `/api/markets/summary` | Public | Market intelligence table |
| Markets | GET | `/api/markets/prices` | Public | Paginated price records |
| Markets | GET | `/api/markets/trends/{crop_id}` | Public | Time-series, seasonal & market comparison |
| Markets | GET | `/api/markets/arrivals/{crop_id}` | Public | Demand vs arrivals trend |
| Markets | POST/DELETE | `/api/markets/prices` | Admin | Manage market prices |
| Markets | POST | `/api/markets/arrivals` | Admin | Add arrival record |
| AI | GET | `/api/recommendations/model-info` | Public | ML metadata |
| AI | POST | `/api/recommendations` | Bearer | Generate top-5 recommendations |
| AI | GET/DELETE | `/api/recommendations/history` | Bearer | View/delete history |
| Profit | POST | `/api/profit/calculate` | Bearer | Calculate & save profit |
| Profit | GET/DELETE | `/api/profit/history` | Bearer | Saved calculations |
| Profit | GET | `/api/profit/compare` | Public | Cross-crop profit comparison |
| Risk | GET | `/api/risk/analysis` | Public | Oversupply & volatility risk analysis |
| Datasets | GET/POST | `/api/datasets` & `/upload` | Admin | CSV import & history |
| Admin | GET | `/api/admin/overview` | Admin | Admin KPIs, logs & users |
| Admin | GET | `/api/admin/audit-logs` | Admin | System audit trail |
