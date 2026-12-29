import streamlit as st
import pandas as pd

from lp_planner import solve_3day_lp

st.set_page_config(
    page_title="UK Dietary & Household Grocery Planner",
    page_icon="🛒",
    layout="wide",
)

# -----------------------------------------------------------------------------
# 1. Government Dietary Recommendations (PHE / COMA & SACN)
# -----------------------------------------------------------------------------

def get_age_bracket(age: int) -> str:
    if age == 1:
        return "1"
    elif 2 <= age <= 3:
        return "2-3"
    elif 4 <= age <= 6:
        return "4-6"
    elif 7 <= age <= 10:
        return "7-10"
    elif 11 <= age <= 14:
        return "11-14"
    elif 15 <= age <= 18:
        return "15-18"
    elif 19 <= age <= 64:
        return "19-64"
    elif 65 <= age <= 74:
        return "65-74"
    else:
        return "75+"


MACROS = {
    ("1", "Males"):       {"Energy (kcal)": 765,  "Energy (MJ)": 3.2,  "Protein (g)": 14.5, "Fat (g)": 0.0,  "Saturated fat (g)": 0.0,  "Carbohydrate (g)": 0.0,  "Free sugars (g)": 0.0,  "Salt (g)": 2.0, "Fibre (g)": 0.0},
    ("1", "Females"):     {"Energy (kcal)": 717,  "Energy (MJ)": 3.0,  "Protein (g)": 14.5, "Fat (g)": 0.0,  "Saturated fat (g)": 0.0,  "Carbohydrate (g)": 0.0,  "Free sugars (g)": 0.0,  "Salt (g)": 2.0, "Fibre (g)": 0.0},
    ("2-3", "Males"):     {"Energy (kcal)": 1088, "Energy (MJ)": 4.55, "Protein (g)": 14.5, "Fat (g)": 0.0,  "Saturated fat (g)": 0.0,  "Carbohydrate (g)": 145.0,"Free sugars (g)": 15.0, "Salt (g)": 2.0, "Fibre (g)": 15.0},
    ("2-3", "Females"):   {"Energy (kcal)": 1004, "Energy (MJ)": 4.2,  "Protein (g)": 14.5, "Fat (g)": 0.0,  "Saturated fat (g)": 0.0,  "Carbohydrate (g)": 134.0,"Free sugars (g)": 13.0, "Salt (g)": 2.0, "Fibre (g)": 15.0},
    ("4-6", "Males"):     {"Energy (kcal)": 1482, "Energy (MJ)": 6.2,  "Protein (g)": 19.7, "Fat (g)": 58.0, "Saturated fat (g)": 18.0, "Carbohydrate (g)": 198.0,"Free sugars (g)": 20.0, "Salt (g)": 3.0, "Fibre (g)": 17.5},
    ("4-6", "Females"):   {"Energy (kcal)": 1378, "Energy (MJ)": 5.8,  "Protein (g)": 19.7, "Fat (g)": 54.0, "Saturated fat (g)": 17.0, "Carbohydrate (g)": 184.0,"Free sugars (g)": 18.0, "Salt (g)": 3.0, "Fibre (g)": 15.0},
    ("7-10", "Males"):    {"Energy (kcal)": 1817, "Energy (MJ)": 7.6,  "Protein (g)": 28.3, "Fat (g)": 71.0, "Saturated fat (g)": 22.0, "Carbohydrate (g)": 242.0,"Free sugars (g)": 24.0, "Salt (g)": 5.0, "Fibre (g)": 20.0},
    ("7-10", "Females"):  {"Energy (kcal)": 1703, "Energy (MJ)": 7.1,  "Protein (g)": 28.3, "Fat (g)": 66.0, "Saturated fat (g)": 21.0, "Carbohydrate (g)": 227.0,"Free sugars (g)": 23.0, "Salt (g)": 5.0, "Fibre (g)": 20.0},
    ("11-14", "Males"):   {"Energy (kcal)": 2500, "Energy (MJ)": 10.5, "Protein (g)": 42.1, "Fat (g)": 97.0, "Saturated fat (g)": 31.0, "Carbohydrate (g)": 333.0,"Free sugars (g)": 33.0, "Salt (g)": 6.0, "Fibre (g)": 25.0},
    ("11-14", "Females"): {"Energy (kcal)": 2000, "Energy (MJ)": 8.4,  "Protein (g)": 41.2, "Fat (g)": 78.0, "Saturated fat (g)": 24.0, "Carbohydrate (g)": 267.0,"Free sugars (g)": 27.0, "Salt (g)": 6.0, "Fibre (g)": 25.0},
    ("15-18", "Males"):   {"Energy (kcal)": 2500, "Energy (MJ)": 10.5, "Protein (g)": 55.2, "Fat (g)": 97.0, "Saturated fat (g)": 31.0, "Carbohydrate (g)": 333.0,"Free sugars (g)": 33.0, "Salt (g)": 6.0, "Fibre (g)": 30.0},
    ("15-18", "Females"): {"Energy (kcal)": 2000, "Energy (MJ)": 8.4,  "Protein (g)": 45.0, "Fat (g)": 78.0, "Saturated fat (g)": 24.0, "Carbohydrate (g)": 267.0,"Free sugars (g)": 27.0, "Salt (g)": 6.0, "Fibre (g)": 30.0},
    ("19-64", "Males"):   {"Energy (kcal)": 2500, "Energy (MJ)": 10.5, "Protein (g)": 55.5, "Fat (g)": 97.0, "Saturated fat (g)": 31.0, "Carbohydrate (g)": 333.0,"Free sugars (g)": 33.0, "Salt (g)": 6.0, "Fibre (g)": 30.0},
    ("19-64", "Females"): {"Energy (kcal)": 2000, "Energy (MJ)": 8.4,  "Protein (g)": 45.0, "Fat (g)": 78.0, "Saturated fat (g)": 24.0, "Carbohydrate (g)": 267.0,"Free sugars (g)": 27.0, "Salt (g)": 6.0, "Fibre (g)": 30.0},
    ("65-74", "Males"):   {"Energy (kcal)": 2342, "Energy (MJ)": 9.8,  "Protein (g)": 53.3, "Fat (g)": 91.0, "Saturated fat (g)": 29.0, "Carbohydrate (g)": 312.0,"Free sugars (g)": 31.0, "Salt (g)": 6.0, "Fibre (g)": 30.0},
    ("65-74", "Females"): {"Energy (kcal)": 1912, "Energy (MJ)": 8.0,  "Protein (g)": 46.5, "Fat (g)": 74.0, "Saturated fat (g)": 23.0, "Carbohydrate (g)": 255.0,"Free sugars (g)": 26.0, "Salt (g)": 6.0, "Fibre (g)": 30.0},
    ("75+", "Males"):     {"Energy (kcal)": 2294, "Energy (MJ)": 9.6,  "Protein (g)": 53.3, "Fat (g)": 89.0, "Saturated fat (g)": 28.0, "Carbohydrate (g)": 306.0,"Free sugars (g)": 31.0, "Salt (g)": 6.0, "Fibre (g)": 30.0},
    ("75+", "Females"):   {"Energy (kcal)": 1840, "Energy (MJ)": 7.7,  "Protein (g)": 46.5, "Fat (g)": 72.0, "Saturated fat (g)": 23.0, "Carbohydrate (g)": 245.0,"Free sugars (g)": 25.0, "Salt (g)": 6.0, "Fibre (g)": 30.0},
}

MICROS = {
    ("1", "Males"):       {"Vitamin A (µg)": 400, "Vitamin C (mg)": 30, "Vitamin D (µg)": 10, "Folate (µg)": 70,  "Iron (mg)": 6.9,  "Calcium (mg)": 350,  "Potassium (mg)": 800,  "Zinc (mg)": 5.0, "Selenium (µg)": 15},
    ("1", "Females"):     {"Vitamin A (µg)": 400, "Vitamin C (mg)": 30, "Vitamin D (µg)": 10, "Folate (µg)": 70,  "Iron (mg)": 6.9,  "Calcium (mg)": 350,  "Potassium (mg)": 800,  "Zinc (mg)": 5.0, "Selenium (µg)": 15},
    ("2-3", "Males"):     {"Vitamin A (µg)": 400, "Vitamin C (mg)": 30, "Vitamin D (µg)": 10, "Folate (µg)": 70,  "Iron (mg)": 6.9,  "Calcium (mg)": 350,  "Potassium (mg)": 800,  "Zinc (mg)": 5.0, "Selenium (µg)": 15},
    ("2-3", "Females"):   {"Vitamin A (µg)": 400, "Vitamin C (mg)": 30, "Vitamin D (µg)": 10, "Folate (µg)": 70,  "Iron (mg)": 6.9,  "Calcium (mg)": 350,  "Potassium (mg)": 800,  "Zinc (mg)": 5.0, "Selenium (µg)": 15},
    ("4-6", "Males"):     {"Vitamin A (µg)": 400, "Vitamin C (mg)": 30, "Vitamin D (µg)": 10, "Folate (µg)": 100, "Iron (mg)": 6.1,  "Calcium (mg)": 450,  "Potassium (mg)": 1100, "Zinc (mg)": 6.5, "Selenium (µg)": 20},
    ("4-6", "Females"):   {"Vitamin A (µg)": 400, "Vitamin C (mg)": 30, "Vitamin D (µg)": 10, "Folate (µg)": 100, "Iron (mg)": 6.1,  "Calcium (mg)": 450,  "Potassium (mg)": 1100, "Zinc (mg)": 6.5, "Selenium (µg)": 20},
    ("7-10", "Males"):    {"Vitamin A (µg)": 500, "Vitamin C (mg)": 30, "Vitamin D (µg)": 10, "Folate (µg)": 150, "Iron (mg)": 8.7,  "Calcium (mg)": 550,  "Potassium (mg)": 2000, "Zinc (mg)": 7.0, "Selenium (µg)": 30},
    ("7-10", "Females"):  {"Vitamin A (µg)": 500, "Vitamin C (mg)": 30, "Vitamin D (µg)": 10, "Folate (µg)": 150, "Iron (mg)": 8.7,  "Calcium (mg)": 550,  "Potassium (mg)": 2000, "Zinc (mg)": 7.0, "Selenium (µg)": 30},
    ("11-14", "Males"):   {"Vitamin A (µg)": 600, "Vitamin C (mg)": 35, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 11.3, "Calcium (mg)": 1000, "Potassium (mg)": 3100, "Zinc (mg)": 9.0, "Selenium (µg)": 45},
    ("11-14", "Females"): {"Vitamin A (µg)": 600, "Vitamin C (mg)": 35, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 14.8, "Calcium (mg)": 800,  "Potassium (mg)": 3100, "Zinc (mg)": 9.0, "Selenium (µg)": 45},
    ("15-18", "Males"):   {"Vitamin A (µg)": 700, "Vitamin C (mg)": 40, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 11.3, "Calcium (mg)": 1000, "Potassium (mg)": 3500, "Zinc (mg)": 9.5, "Selenium (µg)": 70},
    ("15-18", "Females"): {"Vitamin A (µg)": 600, "Vitamin C (mg)": 40, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 14.8, "Calcium (mg)": 800,  "Potassium (mg)": 3500, "Zinc (mg)": 7.0, "Selenium (µg)": 60},
    ("19-64", "Males"):   {"Vitamin A (µg)": 700, "Vitamin C (mg)": 40, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 8.7,  "Calcium (mg)": 700,  "Potassium (mg)": 3500, "Zinc (mg)": 9.5, "Selenium (µg)": 75},
    ("19-64", "Females"): {"Vitamin A (µg)": 600, "Vitamin C (mg)": 40, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 14.8, "Calcium (mg)": 700,  "Potassium (mg)": 3500, "Zinc (mg)": 7.0, "Selenium (µg)": 60},
    ("65-74", "Males"):   {"Vitamin A (µg)": 700, "Vitamin C (mg)": 40, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 8.7,  "Calcium (mg)": 700,  "Potassium (mg)": 3500, "Zinc (mg)": 9.5, "Selenium (µg)": 75},
    ("65-74", "Females"): {"Vitamin A (µg)": 600, "Vitamin C (mg)": 40, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 8.7,  "Calcium (mg)": 700,  "Potassium (mg)": 3500, "Zinc (mg)": 7.0, "Selenium (µg)": 60},
    ("75+", "Males"):     {"Vitamin A (µg)": 700, "Vitamin C (mg)": 40, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 8.7,  "Calcium (mg)": 700,  "Potassium (mg)": 3500, "Zinc (mg)": 9.5, "Selenium (µg)": 75},
    ("75+", "Females"):   {"Vitamin A (µg)": 600, "Vitamin C (mg)": 40, "Vitamin D (µg)": 10, "Folate (µg)": 200, "Iron (mg)": 8.7,  "Calcium (mg)": 700,  "Potassium (mg)": 3500, "Zinc (mg)": 7.0, "Selenium (µg)": 60},
}

TRACKED_NUTRIENTS = [
    "Energy (kcal)", "Protein (g)", "Fat (g)", "Saturated fat (g)",
    "Carbohydrate (g)", "Free sugars (g)", "Salt (g)", "Fibre (g)",
    "Vitamin A (µg)", "Vitamin C (mg)", "Vitamin D (µg)", "Folate (µg)",
    "Iron (mg)", "Calcium (mg)", "Potassium (mg)", "Zinc (mg)", "Selenium (µg)",
]
UPPER_LIMIT_NUTRIENTS = {"Fat (g)", "Saturated fat (g)", "Free sugars (g)", "Salt (g)"}


def get_person_requirements(age: int, sex: str) -> dict:
    bracket = get_age_bracket(age)
    req = dict(MACROS[(bracket, sex)])
    req.update(MICROS[(bracket, sex)])
    if bracket == "4-6":
        req["Fibre (g)"] = 15.0 if age == 4 else 20.0
    if bracket == "19-64" and sex == "Females":
        req["Iron (mg)"] = 14.8 if age <= 50 else 8.7
    req["Bracket"] = bracket
    return req


# -----------------------------------------------------------------------------
# 2. Groceries (per 100g) Dataset
# -----------------------------------------------------------------------------

GROCERIES_DATA = [
    ("Wholemeal bread", "Bakery", "800g loaf", 75, 217, 9.2, 2.5, 0.5, 42.0, 0.0, 1.00, 7.0, 0, 0, 0.0, 40, 2.4, 106, 230, 1.8, 6),
    ("Rolled oats", "Dry Goods", "500g bag", 40, 375, 11.2, 8.2, 1.4, 60.0, 0.0, 0.01, 9.0, 0, 0, 0.0, 56, 3.8, 52, 350, 3.0, 5),
    ("Brown rice (uncooked)", "Dry Goods", "1kg bag", 75, 357, 7.5, 2.8, 0.6, 74.0, 0.0, 0.01, 3.5, 0, 0, 0.0, 20, 1.5, 10, 250, 1.8, 12),
    ("Wholewheat pasta (uncooked)", "Dry Goods", "500g bag", 75, 348, 12.5, 2.5, 0.5, 66.0, 0.0, 0.01, 9.0, 0, 0, 0.0, 30, 3.0, 34, 390, 2.5, 8),
    ("Potatoes (white, boiled)", "Produce", "2kg bag", 175, 72, 1.8, 0.1, 0.0, 16.0, 0.0, 0.01, 1.8, 0, 9, 0.0, 26, 0.4, 6, 320, 0.3, 1),
    ("Semi-skimmed milk", "Dairy", "2L bottle", 200, 46, 3.5, 1.7, 1.1, 4.7, 0.0, 0.10, 0.0, 21, 2, 0.0, 9, 0.0, 120, 156, 0.4, 1),
    ("Greek yogurt (plain)", "Dairy", "500g pot", 125, 115, 6.0, 9.0, 6.0, 3.5, 0.0, 0.10, 0.0, 80, 1, 0.0, 10, 0.1, 125, 140, 0.6, 2),
    ("Cheddar cheese", "Dairy", "350g block", 30, 416, 25.4, 34.9, 21.7, 0.1, 0.0, 1.80, 0.0, 364, 0, 0.3, 34, 0.3, 739, 75, 4.1, 15),
    ("Eggs (whole, raw)", "Dairy & Eggs", "6-pack (~360g)", 60, 131, 12.6, 9.0, 2.5, 0.0, 0.0, 0.35, 0.0, 126, 0, 3.2, 47, 1.9, 46, 130, 1.3, 23),
    ("Chicken breast (raw)", "Meat & Fish", "500g pack", 150, 106, 24.0, 1.1, 0.3, 0.0, 0.0, 0.15, 0.0, 0, 0, 0.0, 6, 0.4, 5, 380, 0.7, 12),
    ("Salmon fillet (raw)", "Meat & Fish", "260g pack", 130, 200, 20.4, 13.0, 2.5, 0.0, 0.0, 0.12, 0.0, 13, 0, 8.0, 26, 0.4, 21, 360, 0.4, 25),
    ("Cod fillet (raw)", "Meat & Fish", "250g pack", 125, 80, 18.0, 0.7, 0.1, 0.0, 0.0, 0.15, 0.0, 2, 0, 0.0, 12, 0.1, 9, 360, 0.4, 28),
    ("Lean beef mince (5% fat, raw)", "Meat & Fish", "500g pack", 125, 130, 21.0, 5.0, 2.1, 0.0, 0.0, 0.18, 0.0, 0, 0, 0.5, 10, 2.1, 8, 350, 4.5, 10),
    ("Red lentils (dried)", "Tins & Dry Goods", "500g bag", 60, 318, 23.8, 1.3, 0.2, 56.0, 0.0, 0.02, 10.7, 4, 0, 0.0, 45, 7.6, 51, 710, 3.1, 8),
    ("Chickpeas (tinned, drained)", "Tins & Dry Goods", "400g tin", 120, 122, 7.2, 2.9, 0.3, 17.0, 0.0, 0.50, 5.4, 3, 0, 0.0, 40, 1.5, 46, 170, 1.0, 3),
    ("Broccoli (raw)", "Produce", "350g head", 80, 35, 4.4, 0.9, 0.2, 3.2, 0.0, 0.02, 3.8, 97, 79, 0.0, 90, 1.0, 48, 370, 0.6, 1),
    ("Spinach (raw)", "Produce", "200g bag", 80, 25, 2.8, 0.8, 0.1, 1.6, 0.0, 0.20, 2.1, 589, 26, 0.0, 150, 2.1, 170, 500, 0.7, 1),
    ("Carrots (raw)", "Produce", "1kg bag", 80, 33, 0.6, 0.3, 0.1, 7.9, 0.0, 0.06, 3.9, 1960, 4, 0.0, 28, 0.3, 25, 270, 0.1, 1),
    ("Bananas", "Produce", "5-pack (~550g)", 100, 81, 1.2, 0.1, 0.0, 20.3, 0.0, 0.00, 1.4, 3, 9, 0.0, 14, 0.2, 6, 330, 0.2, 1),
    ("Apples", "Produce", "6-pack (~750g)", 125, 51, 0.6, 0.5, 0.1, 11.6, 0.0, 0.00, 1.2, 3, 6, 0.0, 1, 0.1, 4, 100, 0.0, 0),
    ("Oranges", "Produce", "5-pack (~700g)", 130, 37, 0.8, 0.2, 0.0, 8.2, 0.0, 0.00, 1.7, 5, 52, 0.0, 31, 0.1, 40, 150, 0.1, 0),
    ("Olive oil", "Oils & Spreads", "500ml bottle", 10, 899, 0.0, 99.9, 14.3, 0.0, 0.0, 0.00, 0.0, 0, 0, 0.0, 0, 0.4, 0, 0, 0.0, 0),
    ("Walnuts", "Dry Goods", "150g bag", 30, 688, 14.7, 68.5, 7.5, 3.3, 0.0, 0.01, 6.5, 2, 0, 0.0, 66, 2.9, 94, 450, 2.7, 5),
    ("Tofu (firm)", "Meat Alternatives", "300g pack", 100, 120, 12.0, 7.0, 1.0, 1.5, 0.0, 0.02, 1.0, 0, 0, 0.0, 15, 2.0, 350, 120, 0.8, 9),
]

GROCERY_COLS = [
    "Food", "Category", "Pack Size", "Typical Portion (g)",
    "Energy (kcal)", "Protein (g)", "Fat (g)", "Saturated fat (g)",
    "Carbohydrate (g)", "Free sugars (g)", "Salt (g)", "Fibre (g)",
    "Vitamin A (µg)", "Vitamin C (mg)", "Vitamin D (µg)", "Folate (µg)",
    "Iron (mg)", "Calcium (mg)", "Potassium (mg)", "Zinc (mg)", "Selenium (µg)",
]
groceries_df = pd.DataFrame(GROCERIES_DATA, columns=GROCERY_COLS).set_index("Food")

DEFAULT_1DAY_BASKET = {
    "Wholemeal bread": 450,
    "Rolled oats": 250,
    "Brown rice (uncooked)": 250,
    "Potatoes (white, boiled)": 600,
    "Semi-skimmed milk": 1200,
    "Greek yogurt (plain)": 300,
    "Cheddar cheese": 120,
    "Eggs (whole, raw)": 240,
    "Chicken breast (raw)": 400,
    "Salmon fillet (raw)": 260,
    "Red lentils (dried)": 180,
    "Chickpeas (tinned, drained)": 240,
    "Broccoli (raw)": 300,
    "Spinach (raw)": 200,
    "Carrots (raw)": 350,
    "Bananas": 400,
    "Oranges": 350,
    "Olive oil": 40,
    "Walnuts": 60,
}

MEAL_WEIGHTS = {
    "Rolled oats": {"Breakfast": 1.0, "Lunch": 0.0, "Dinner": 0.0},
    "Walnuts": {"Breakfast": 0.6, "Lunch": 0.4, "Dinner": 0.0},
    "Red lentils (dried)": {"Breakfast": 0.0, "Lunch": 0.6, "Dinner": 0.4},
    "Tofu (firm)": {"Breakfast": 0.0, "Lunch": 0.6, "Dinner": 0.4},
    "Spinach (raw)": {"Breakfast": 0.2, "Lunch": 0.4, "Dinner": 0.4},
    "Cheddar cheese": {"Breakfast": 0.1, "Lunch": 0.5, "Dinner": 0.4},
    "Wholewheat pasta (uncooked)": {"Breakfast": 0.0, "Lunch": 0.2, "Dinner": 0.8},
    "Salmon fillet (raw)": {"Breakfast": 0.0, "Lunch": 0.2, "Dinner": 0.8},
    "Broccoli (raw)": {"Breakfast": 0.0, "Lunch": 0.3, "Dinner": 0.7},
}


def build_meal_schedule(basket_df: pd.DataFrame, days: int = 3) -> pd.DataFrame:
    rows = []
    for _, r in basket_df.iterrows():
        food = r["Food"]
        total_g = float(r["3-Day Qty (g)"])
        weights = MEAL_WEIGHTS.get(food, {"Breakfast": 0.2, "Lunch": 0.4, "Dinner": 0.4})
        w_sum = sum(weights.values()) or 1.0
        for day in range(1, days + 1):
            for meal, w in weights.items():
                grams = (total_g / days) * (w / w_sum)
                if grams >= 1.0:
                    rows.append({
                        "Day": f"Day {day}",
                        "Meal": meal,
                        "Food": food,
                        "Household Qty (g)": round(grams, 0),
                    })
    return pd.DataFrame(rows)


# -----------------------------------------------------------------------------
# 3. Session State Initialization
# -----------------------------------------------------------------------------

if "household" not in st.session_state:
    st.session_state.household = [
        {"name": "Adult Female (28)", "age": 28, "sex": "Females"},
        {"name": "Adult Male (27)", "age": 27, "sex": "Males"},
        {"name": "Child Male (12)", "age": 12, "sex": "Males"},
        {"name": "Child Female (4)", "age": 4, "sex": "Females"},
    ]

if "basket_grams" not in st.session_state:
    st.session_state.basket_grams = {food: 0 for food in groceries_df.index}
    for food, grams in DEFAULT_1DAY_BASKET.items():
        st.session_state.basket_grams[food] = grams


# -----------------------------------------------------------------------------
# 4. Sidebar: Household Builder & Horizon
# -----------------------------------------------------------------------------

st.title("🛒 UK Household Nutrition & Grocery Planner")
st.caption(
    "Combines Public Health England *Government Dietary Recommendations* (COMA/SACN) "
    "with the *Groceries (per 100g)* dataset and linear programming (HiGHS) to plan meals and track slack."
)

st.sidebar.header("Planning Horizon")
planning_days = st.sidebar.slider("Days to plan", min_value=1, max_value=14, value=3)

st.sidebar.header("Household Makeup")
if st.sidebar.button("Reset to Example (28F, 27M, 12M, 4F)", use_container_width=True):
    st.session_state.household = [
        {"name": "Adult Female (28)", "age": 28, "sex": "Females"},
        {"name": "Adult Male (27)", "age": 27, "sex": "Males"},
        {"name": "Child Male (12)", "age": 12, "sex": "Males"},
        {"name": "Child Female (4)", "age": 4, "sex": "Females"},
    ]
    st.rerun()

with st.sidebar.expander("➕ Add Household Member", expanded=False):
    new_name = st.text_input("Label", value="Member")
    new_age = st.number_input("Age (years)", min_value=1, max_value=110, value=35, step=1)
    new_sex = st.radio("Sex", options=["Females", "Males"], horizontal=True)
    if st.button("Add Member", use_container_width=True):
        st.session_state.household.append({"name": new_name.strip() or f"Age {new_age}", "age": int(new_age), "sex": new_sex})
        st.rerun()

remove_indices = []
for idx, member in enumerate(st.session_state.household):
    cols = st.sidebar.columns([3, 2, 2, 1])
    member["name"] = cols[0].text_input("Name", value=member["name"], key=f"name_{idx}", label_visibility="collapsed")
    member["age"] = int(cols[1].number_input("Age", min_value=1, max_value=110, value=int(member["age"]), key=f"age_{idx}", label_visibility="collapsed"))
    member["sex"] = cols[2].selectbox("Sex", options=["Females", "Males"], index=0 if member["sex"] == "Females" else 1, key=f"sex_{idx}", label_visibility="collapsed")
    if cols[3].button("✕", key=f"del_{idx}"):
        remove_indices.append(idx)

if remove_indices:
    st.session_state.household = [m for i, m in enumerate(st.session_state.household) if i not in remove_indices]
    st.rerun()

if not st.session_state.household:
    st.warning("Add at least one household member in the sidebar to compute targets.")
    st.stop()


# -----------------------------------------------------------------------------
# 5. Compute Individual & Household Targets
# -----------------------------------------------------------------------------

person_rows = []
for member in st.session_state.household:
    req = get_person_requirements(member["age"], member["sex"])
    row = {"Member": member["name"], "Age": member["age"], "Sex": member["sex"], "Bracket": req["Bracket"]}
    for n in TRACKED_NUTRIENTS:
        row[n] = req[n]
    person_rows.append(row)

targets_df = pd.DataFrame(person_rows).set_index("Member")
hh_targets = targets_df[TRACKED_NUTRIENTS].sum()
hh_period_targets = hh_targets * planning_days

basket_totals = {n: 0.0 for n in TRACKED_NUTRIENTS}
for food, grams in st.session_state.basket_grams.items():
    if grams <= 0:
        continue
    factor = grams / 100.0
    for n in TRACKED_NUTRIENTS:
        basket_totals[n] += float(groceries_df.loc[food, n]) * factor


# -----------------------------------------------------------------------------
# 6. Top Summary Metrics
# -----------------------------------------------------------------------------

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Household Size", f"{len(targets_df)} people")
m2.metric(f"{planning_days}d Energy Target", f"{hh_period_targets['Energy (kcal)']:,.0f} kcal", f"Basket: {basket_totals['Energy (kcal)']:,.0f}")
m3.metric(f"{planning_days}d Protein Target", f"{hh_period_targets['Protein (g)']:.1f} g", f"Basket: {basket_totals['Protein (g)']:.1f} g")
m4.metric(f"{planning_days}d Fibre Target", f"{hh_period_targets['Fibre (g)']:.0f} g", f"Basket: {basket_totals['Fibre (g)']:.1f} g")
m5.metric(f"{planning_days}d Iron Target", f"{hh_period_targets['Iron (mg)']:.1f} mg", f"Basket: {basket_totals['Iron (mg)']:.1f} mg")

st.divider()

tab_lp, tab_shop, tab_individuals, tab_household, tab_notes = st.tabs([
    "📐 LP 3-Day Plan (B/L/D)",
    "🛒 Manual Basket",
    "👤 Individual Coverage",
    "🏠 Household Totals",
    "📝 Supplements & Notes",
])

# -----------------------------------------------------------------------------
# Tab 1: LP 3-Day Plan (Breakfast, Lunch & Dinner)
# -----------------------------------------------------------------------------

with tab_lp:
    ok, lp_basket, slack_df = solve_3day_lp(groceries_df, hh_targets.to_dict(), days=planning_days)
    if not ok:
        st.error("LP solver did not converge; try adjusting food bounds or household members.")
    else:
        col_l, col_r = st.columns([3, 2])
        with col_l:
            st.markdown(f"#### Optimal {planning_days}-Day Household Basket")
            st.dataframe(lp_basket, use_container_width=True, hide_index=True)
            st.download_button(
                f"Download {planning_days}-Day LP Basket (CSV)",
                data=lp_basket.to_csv(index=False).encode("utf-8"),
                file_name=f"lp_household_basket_{planning_days}d.csv",
                mime="text/csv",
            )
        with col_r:
            st.markdown("#### Slack, Surplus & Headroom Diagnostics")
            st.dataframe(slack_df, use_container_width=True, hide_index=True)

        st.markdown(f"#### {planning_days}-Day Breakfast, Lunch & Dinner Schedule")
        schedule_df = build_meal_schedule(lp_basket, days=planning_days)
        if not schedule_df.empty:
            st.dataframe(schedule_df, use_container_width=True, hide_index=True)

            alloc_mode = st.radio(
                "Per-member portion allocation for each meal slot",
                options=["Energy-weighted share", "Equal per-person share"],
                horizontal=True,
                key="lp_alloc_mode",
            )
            total_kcal_target = max(float(hh_targets["Energy (kcal)"]), 1.0)
            n_people = len(targets_df)

            member_schedule = schedule_df.copy()
            for member_name, req_row in targets_df.iterrows():
                share = (float(req_row["Energy (kcal)"]) / total_kcal_target) if alloc_mode.startswith("Energy") else (1.0 / n_people)
                member_schedule[member_name] = (member_schedule["Household Qty (g)"] * share).round(0)

            st.markdown("#### Estimated Per-Member Meal Portions (g)")
            st.dataframe(member_schedule, use_container_width=True, hide_index=True)


# -----------------------------------------------------------------------------
# Tab 2: Manual Basket
# -----------------------------------------------------------------------------

with tab_shop:
    col_btn1, col_btn2, col_info = st.columns([2, 2, 5])
    if col_btn1.button("Load Suggested Basket", use_container_width=True):
        for food in groceries_df.index:
            st.session_state.basket_grams[food] = DEFAULT_1DAY_BASKET.get(food, 0)
        st.rerun()
    if col_btn2.button("Clear Basket", use_container_width=True):
        st.session_state.basket_grams = {food: 0 for food in groceries_df.index}
        st.rerun()
    col_info.caption("Adjust grams manually to compare a custom basket against your period targets.")

    editor_df = pd.DataFrame({
        "Category": groceries_df["Category"],
        "Pack Size": groceries_df["Pack Size"],
        "Typical Portion (g)": groceries_df["Typical Portion (g)"],
        "Planned Qty (g)": [int(st.session_state.basket_grams.get(f, 0)) for f in groceries_df.index],
        "Energy (kcal)": groceries_df["Energy (kcal)"],
        "Protein (g)": groceries_df["Protein (g)"],
        "Fibre (g)": groceries_df["Fibre (g)"],
        "Iron (mg)": groceries_df["Iron (mg)"],
    }, index=groceries_df.index)

    edited = st.data_editor(
        editor_df,
        use_container_width=True,
        disabled=["Category", "Pack Size", "Typical Portion (g)", "Energy (kcal)", "Protein (g)", "Fibre (g)", "Iron (mg)"],
        column_config={
            "Planned Qty (g)": st.column_config.NumberColumn(min_value=0, max_value=25000, step=25),
        },
    )
    st.session_state.basket_grams = {food: int(val) for food, val in edited["Planned Qty (g)"].items()}


# -----------------------------------------------------------------------------
# Tab 3: Individual Coverage
# -----------------------------------------------------------------------------

with tab_individuals:
    allocation_mode = st.radio(
        "How is the manual basket allocated across household members?",
        options=[
            "Energy-weighted share (proportional to each member's kcal target)",
            "Equal per-person share (1 / N)",
        ],
        horizontal=True,
    )

    total_kcal_target = max(float(hh_targets["Energy (kcal)"]), 1.0)
    n_people = len(targets_df)

    key_nutrients = [
        "Energy (kcal)", "Protein (g)", "Carbohydrate (g)", "Fibre (g)",
        "Vitamin A (µg)", "Vitamin C (mg)", "Vitamin D (µg)", "Folate (µg)",
        "Iron (mg)", "Calcium (mg)", "Potassium (mg)", "Zinc (mg)", "Selenium (µg)",
    ]

    coverage_matrix = {}
    for member_name, req_row in targets_df.iterrows():
        share = (float(req_row["Energy (kcal)"]) / total_kcal_target) if allocation_mode.startswith("Energy-weighted") else (1.0 / n_people)
        member_cov = {}
        for n in key_nutrients:
            target_val = float(req_row[n]) * planning_days
            allocated_val = basket_totals[n] * share
            member_cov[n] = (allocated_val / target_val * 100.0) if target_val > 0 else 0.0
        coverage_matrix[member_name] = member_cov

    cov_df = pd.DataFrame(coverage_matrix).T
    st.markdown(f"#### % of Each Individual's {planning_days}-Day Requirement Met by Manual Basket")
    st.dataframe(cov_df.style.format("{:.0f}%"), use_container_width=True)


# -----------------------------------------------------------------------------
# Tab 4: Household Totals
# -----------------------------------------------------------------------------

with tab_household:
    st.markdown("#### Individual Daily Targets")
    st.dataframe(targets_df, use_container_width=True)

    st.markdown(f"#### Household {planning_days}-Day Total vs. Manual Basket")
    hh_comp = []
    for n in TRACKED_NUTRIENTS:
        t_val = float(hh_period_targets[n])
        b_val = float(basket_totals[n])
        pct = (b_val / t_val * 100.0) if t_val > 0 else 0.0
        hh_comp.append({
            "Nutrient": n,
            "Type": "Upper limit" if n in UPPER_LIMIT_NUTRIENTS else "Minimum target",
            f"{planning_days}-Day Target": round(t_val, 1),
            "Manual Basket Total": round(b_val, 1),
            "% Coverage": round(pct, 1),
        })
    st.dataframe(pd.DataFrame(hh_comp), use_container_width=True, hide_index=True)


# -----------------------------------------------------------------------------
# Tab 5: Supplements & Notes
# -----------------------------------------------------------------------------

with tab_notes:
    for member in st.session_state.household:
        age, sex, name = member["age"], member["sex"], member["name"]
        notes = []
        if age < 5:
            notes.append("Vitamin A, C & D supplement advised (unless receiving ≥500ml/day infant formula).")
        else:
            notes.append("Consider a daily 10µg Vitamin D supplement (especially Oct–Mar, or year-round if low sun exposure).")
        if sex == "Females" and 11 <= age <= 50:
            notes.append("Iron (14.8 mg/day) may be insufficient for heavy menstrual losses.")
        if sex == "Females" and 15 <= age <= 50:
            notes.append("400µg/day folic acid supplement advised up to 12th week of pregnancy if applicable.")
        st.markdown(f"**{name}** (Age {age}, {sex[:-1]}): " + " | ".join(notes))

    st.caption(
        "Note: Recommendations apply to the general population. "
        "Consult a GP or registered dietitian for medical dietary advice."
    )
