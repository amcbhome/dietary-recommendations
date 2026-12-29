import numpy as np
import pandas as pd
from scipy.optimize import linprog

MIN_NUTRIENTS = [
    "Energy (kcal)", "Protein (g)", "Carbohydrate (g)", "Fibre (g)",
    "Vitamin A (µg)", "Vitamin C (mg)", "Vitamin D (µg)", "Folate (µg)",
    "Iron (mg)", "Calcium (mg)", "Potassium (mg)", "Zinc (mg)", "Selenium (µg)",
]
MAX_NUTRIENTS = ["Fat (g)", "Saturated fat (g)", "Free sugars (g)", "Salt (g)"]

MEAL_SLOTS = [
    ("Day 1", "Breakfast"), ("Day 1", "Lunch"), ("Day 1", "Dinner"),
    ("Day 2", "Breakfast"), ("Day 2", "Lunch"), ("Day 2", "Dinner"),
    ("Day 3", "Breakfast"), ("Day 3", "Lunch"), ("Day 3", "Dinner"),
]


def solve_3day_lp(groceries_df: pd.DataFrame, daily_targets: dict, days: int = 3):
    n = len(groceries_df)
    m_min, m_max = len(MIN_NUTRIENTS), len(MAX_NUTRIENTS)

    A_min = groceries_df[MIN_NUTRIENTS].to_numpy(dtype=float)
    T_min = np.array([daily_targets[k] * days for k in MIN_NUTRIENTS], dtype=float)
    A_max = groceries_df[MAX_NUTRIENTS].to_numpy(dtype=float)
    T_max = np.array([daily_targets[k] * days for k in MAX_NUTRIENTS], dtype=float)

    A_ub = np.vstack([
        np.hstack([-A_min.T, -np.eye(m_min), np.zeros((m_min, m_max))]),
        np.hstack([A_max.T, np.zeros((m_max, m_min)), -np.eye(m_max)]),
    ])
    b_ub = np.concatenate([-T_min, T_max])

    w_min = np.array([
        2.0 if k == "Energy (kcal)" else 0.5 if k == "Vitamin D (µg)" else 1.0
        for k in MIN_NUTRIENTS
    ]) / np.maximum(T_min, 1e-9)
    w_max = np.array([1.5 if k in ("Salt (g)", "Saturated fat (g)") else 1.0 for k in MAX_NUTRIENTS]) / np.maximum(T_max, 1e-9)

    c = np.concatenate([np.full(n, 1e-4), w_min, w_max])

    bounds = []
    for food in groceries_df.index:
        cap = 2.5 if food == "Olive oil" else 3.0 if food == "Walnuts" else 5.0 if food == "Cheddar cheese" else 60.0 if food == "Semi-skimmed milk" else 25.0
        bounds.append((0.0, cap))
    bounds.extend([(0.0, None)] * (m_min + m_max))

    res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
    x = res.x[:n]
    s_under = res.x[n:n + m_min]
    s_over = res.x[n + m_min:]

    basket = pd.DataFrame({
        "Food": groceries_df.index,
        "Category": groceries_df["Category"].values,
        "3-Day Qty (g)": np.round(x * 100, 0),
        "Per Day (g)": np.round(x * 100 / days, 0),
    })
    basket = basket[basket["3-Day Qty (g)"] > 0].sort_values(["Category", "3-Day Qty (g)"], ascending=[True, False])

    slack_rows = []
    for i, k in enumerate(MIN_NUTRIENTS):
        actual = float(A_min.T[i] @ x)
        slack_rows.append({
            "Nutrient": k, "Type": "Min Target", "Actual": round(actual, 1),
            "3-Day Target": round(T_min[i], 1), "Coverage %": round(actual / T_min[i] * 100, 1),
            "Shortfall Slack": round(s_under[i], 1), "Surplus / Headroom": round(max(0.0, actual - T_min[i]), 1),
        })
    for i, k in enumerate(MAX_NUTRIENTS):
        actual = float(A_max.T[i] @ x)
        slack_rows.append({
            "Nutrient": k, "Type": "Max Cap", "Actual": round(actual, 1),
            "3-Day Target": round(T_max[i], 1), "Coverage %": round(actual / T_max[i] * 100, 1),
            "Shortfall Slack": round(s_over[i], 1), "Surplus / Headroom": round(max(0.0, T_max[i] - actual), 1),
        })

    return res.success, basket, pd.DataFrame(slack_rows)
