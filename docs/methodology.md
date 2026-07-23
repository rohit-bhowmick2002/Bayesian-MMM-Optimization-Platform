# Methodology: Improved Marketing Mix Modeling (MMM)

## 1. Enhancements in Version 2.0

This iteration introduces several critical improvements over the initial baseline model to reach enterprise-grade reliability:

### 1.1 Out-of-Sample Validation (Backtesting)
The model now splits the data into **Train** and **Test** sets. We hold out the most recent 8 weeks of data.
- **Success Metric:** Test MAPE (Mean Absolute Percentage Error).
- **Purpose:** This ensures the model isn't just "explaining the past" but has actual predictive power for future budget planning.

### 1.2 Integration of External Demand Drivers (Enrichment)
We added two key business drivers that were missing in the baseline:
- **Price Control:** Calculated as `GMV / Units_sold`. Price elasticity is a major factor in sales that, if ignored, can bias the perceived effectiveness of marketing.
- **Customer Sentiment (NPS):** Integrated from the `MonthlyNPSscore.csv`. Brand health (NPS) acts as a long-term base driver for sales.

### 1.3 Experiment Tracking with MLflow
All model runs are now tracked in **MLflow**.
- **Logged:** Training MAPE, Test MAPE, Max R-hat (convergence), and model artifacts (`.nc` files).
- **Benefit:** Allows for rigorous comparison between different adstock decay assumptions or prior distributions.

### 1.4 Improved Optimization Engine
The optimization endpoint in the API was upgraded from a balanced heuristic to a real non-linear solver (`scipy.optimize.minimize` with SLSQP).
- It accounts for the specific **Hill Saturation** parameters learned by the model to find the point where marginal ROI is equal across all channels.

## 2. Updated Model Structure

$$ Sales_t = \beta_0 + \sum Media_t + \beta_{price} \cdot Price_t + \beta_{nps} \cdot NPS_t + \beta_{sale} \cdot Promo_t + Seasonality_t + \epsilon_t $$

By including $Price_t$ and $NPS_t$, we effectively "clean" the marketing coefficients from being confounded by price drops or shifts in brand sentiment.
