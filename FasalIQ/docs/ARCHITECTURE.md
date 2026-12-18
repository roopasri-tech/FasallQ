# FasalIQ System Architecture

```
┌──────────────────────────────────┐
│  React + Vite + Tailwind (Vercel)│
│  Recharts • React Router • Axios │
└────────────────┬─────────────────┘
                 │ HTTPS + JWT Bearer
                 ▼
┌──────────────────────────────────┐
│  FastAPI Backend (Render)        │
│  - Auth & RBAC (PyJWT + bcrypt)  │
│  - Farmers / Farms CRUD          │
│  - Hybrid AI Recommendation Svc  │
│  - Market Intel & CSV Importer   │
│  - Profit & Risk Analysis Svcs   │
│  - Admin & Audit Logging         │
└───────┬──────────────────┬───────┘
        │                  │
        ▼                  ▼
┌────────────────┐  ┌─────────────────────────┐
│ Scikit-learn   │  │ PostgreSQL (Neon/Local) │
│ RandomForest   │  │ 11 Normalized Tables    │
│ (.joblib)      │  │ SQLAlchemy + Alembic    │
└────────────────┘  └─────────────────────────┘
```

## Hybrid Recommendation Scoring

FasalIQ combines two complementary layers:

1. **Agronomic Rule Engine:** Checks season compatibility, soil match, soil pH window, water availability vs. requirement, state suitability, budget feasibility, sustainability score, and optional crop preferences.
2. **Machine Learning (`RandomForestClassifier`):** Trained on `sample_crop_training_data.csv` (15 crops × 140 rows = 2,100 samples) producing crop suitability probabilities.
3. **Market Risk Adjustment:** Integrates historical price volatility and arrival-to-demand supply pressure ratio from `market_prices` and `market_arrivals`, penalizing oversupplied crops and attaching clear human-readable explanations.
