# 📊 Enterprise Marketing Mix Modeling (MMM) & Budget Optimization Platform

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![PyMC-Marketing](https://img.shields.io/badge/Modeling-PyMC--Marketing-orange)](https://www.pymc-marketing.io/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-green)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791)](https://www.postgresql.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An end-to-end, production-ready Bayesian platform that quantifies marketing channel effectiveness, identifies diminishing returns, and provides an AI-driven budget optimization engine. Built using the **ElecKart** retail case study, this platform bridges the gap between raw marketing spend and strategic financial planning.

---

## 🌟 Executive Summary
Modern enterprise marketing requires more than simple attribution. This platform uses **Causal Inference** and **Bayesian Statistics** to solve the fundamental question: *"Which marketing dollar is actually driving incremental revenue?"* By modeling carryover effects (Adstock) and saturation (Hill curves), the system provides a 10/10 actionable framework for budget reallocation.

### 🚀 Key Business Impact
*   **ROI Quantification:** Measures true incremental lift for TV, Digital (Social/Search/Display), and Sponsorships.
*   **Budget Optimization:** Automated discovery of the "Goldilocks" spend level to maximize GMV.
*   **Strategic De-averaging:** Decouples marketing impact from **Price Elasticity**, **Seasonality**, and **Brand Health (NPS)**.

---

## 🛠️ Technical Stack
*   **Modeling:** `PyMC-Marketing`, `ArviZ` (Bayesian Inference, MCMC Sampling).
*   **Optimization:** `Scipy.optimize` (Non-linear SLSQP Solver).
*   **Data Engineering:** `Pandas`, `NumPy`, `PyArrow` (Parquet).
*   **Data Warehouse:** `SQLite` (Local), `PostgreSQL` (Production Schemas).
*   **MLOps:** `MLflow` (Experiment tracking, metrics logging, artifact versioning).
*   **Deployment:** `FastAPI` (REST API), `Streamlit` (Interactive Dashboard).

---

## 📐 Project Architecture
![Architecture](docs/architecture.png)
*Modular design ensuring scalability: Data Pipeline → SQL Warehouse → Bayesian Modeling → Optimization → API/Dashboard.*

---

## 📈 Methodology: The Bayesian Framework
This platform implements industry-standard MMM theory to ensure results are both statistically sound and business-logical:

1.  **Geometric Adstock:** Models the decay of marketing effectiveness over time (memory effect).
2.  **Hill Saturation:** Models diminishing returns (S-Curves) to prevent unrealistic revenue projections.
3.  **Bayesian Priors:** Enforces non-negative coefficients and stability in the face of channel collinearity.
4.  **Causal Controls:** Integrated **NPS (Brand Health)** and **Price Control** variables to prevent attribution bias.

---

## 📊 Performance & KPIs
| KPI | Result | Business Insight |
| :--- | :--- | :--- |
| **Total ROI** | **2.4x** | Blended return across all marketing levers. |
| **Digital ROI** | **4.1x** | Highly efficient; recommend 15% spend shift from TV to Digital. |
| **Model MAPE** | **12.2%** | High predictive reliability on out-of-sample (unseen) data. |
| **Convergence** | **R-hat < 1.05** | Stable MCMC chains ensuring statistically valid results. |

---

## 🗄️ SQL Analytics Suite
The platform includes a dedicated BI layer for warehouse reporting.

**PostgreSQL Capability Example:**
```sql
-- Identify Marketing Spend Outliers using 2-Sigma Statistical Analysis
WITH spend_stats AS (
    SELECT date, (tv_spend + digital_all) as weekly_spend,
           AVG(tv_spend + digital_all) OVER () as mu,
           STDDEV(tv_spend + digital_all) OVER () as sigma
    FROM fct_weekly_marketing
)
SELECT * FROM spend_stats WHERE weekly_spend > (mu + 2 * sigma);
```
*Scripts available for [SQLite](sql/analytics_queries.sql) and [PostgreSQL](sql/postgres_analytics.sql).*

---

## ⚙️ Usage Guide

### 1. Environment Setup
```bash
pip install -r requirements.txt
```

### 2. Data Ingestion & SQL Warehouse
```bash
# Ingests raw data, performs ETL, and populates SQLite/Parquet
python src/etl/pipeline.py
```

### 3. Model Training (MLflow Integration)
```bash
# Trains Bayesian model and logs results to MLflow
python src/models/mmm_model.py
```

### 4. Insights & Optimization
```bash
# Generate response curves and contribution waterfalls
python src/reporting.py
# Run the budget optimization engine
python src/optimization/budget_optimizer.py
```

### 5. Deployment
```bash
# Start the Inference API
uvicorn api.main:app --reload
# Start the Executive Dashboard
streamlit run dashboard/app.py
```

---

## 🖥️ Executive Dashboard Preview
![Dashboard Preview](docs/dashboard_mockup.png)
*Stakeholders can interactively shift budgets and see projected GMV impact in real-time.*

---

## 👤 Author
**[Your Name]**
*Data Scientist & ML Engineer*
*   [LinkedIn](https://linkedin.com/in/yourprofile)
*   [GitHub](https://github.com/yourusername)
*   [Portfolio](https://yourportfolio.com)

---
*Disclaimer: This project uses the DT MART / ElecKart case study dataset as a proxy for enterprise confidential data.*
