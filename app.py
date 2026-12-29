import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="UK Dietary Recommendations Profile",
    page_icon="🥗",
    layout="wide",
)

# -----------------------------------------------------------------------------
# Data from the "Government Dietary Recommendations" Google Sheet
# -----------------------------------------------------------------------------

# Age bracket mapping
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


# Table 1 & Table 2: Energy, Macronutrients, Salt, and Fibre
MACROS = {
    ("1", "Males"):      {"Energy (MJ/day)": "3.2",  "Energy (kcal/day)": "765",  "Protein (g/day)": "14.5", "Fat (g/day) [Less than]": "—",  "Saturated fat (g/day) [Less than]": "—",  "Polyunsaturated fat (g/day)": "—",  "Monounsaturated fat (g/day)": "—",  "Carbohydrate (g/day) [At least]": "—",   "Free sugars (g/day) [Less than]": "—",  "Salt (g/day) [Less than]": "2.0", "Dietary fibre (g/day)": "—"},
    ("1", "Females"):    {"Energy (MJ/day)": "3.0",  "Energy (kcal/day)": "717",  "Protein (g/day)": "14.5", "Fat (g/day) [Less than]": "—",  "Saturated fat (g/day) [Less than]": "—",  "Polyunsaturated fat (g/day)": "—",  "Monounsaturated fat (g/day)": "—",  "Carbohydrate (g/day) [At least]": "—",   "Free sugars (g/day) [Less than]": "—",  "Salt (g/day) [Less than]": "2.0", "Dietary fibre (g/day)": "—"},
    ("2-3", "Males"):    {"Energy (MJ/day)": "4.55", "Energy (kcal/day)": "1088", "Protein (g/day)": "14.5", "Fat (g/day) [Less than]": "—",  "Saturated fat (g/day) [Less than]": "—",  "Polyunsaturated fat (g/day)": "—",  "Monounsaturated fat (g/day)": "—",  "Carbohydrate (g/day) [At least]": "145", "Free sugars (g/day) [Less than]": "15", "Salt (g/day) [Less than]": "2.0", "Dietary fibre (g/day)": "15"},
    ("2-3", "Females"):  {"Energy (MJ/day)": "4.2",  "Energy (kcal/day)": "1004", "Protein (g/day)": "14.5", "Fat (g/day) [Less than]": "—",  "Saturated fat (g/day) [Less than]": "—",  "Polyunsaturated fat (g/day)": "—",  "Monounsaturated fat (g/day)": "—",  "Carbohydrate (g/day) [At least]": "134", "Free sugars (g/day) [Less than]": "13", "Salt (g/day) [Less than]": "2.0", "Dietary fibre (g/day)": "15"},
    ("4-6", "Males"):    {"Energy (MJ/day)": "6.2",  "Energy (kcal/day)": "1482", "Protein (g/day)": "19.7", "Fat (g/day) [Less than]": "58", "Saturated fat (g/day) [Less than]": "18", "Polyunsaturated fat (g/day)": "11", "Monounsaturated fat (g/day)": "21", "Carbohydrate (g/day) [At least]": "198", "Free sugars (g/day) [Less than]": "20", "Salt (g/day) [Less than]": "3.0", "Dietary fibre (g/day)": "15 (4y) / 20 (5–6y)"},
    ("4-6", "Females"):  {"Energy (MJ/day)": "5.8",  "Energy (kcal/day)": "1378", "Protein (g/day)": "19.7", "Fat (g/day) [Less than]": "54", "Saturated fat (g/day) [Less than]": "17", "Polyunsaturated fat (g/day)": "10", "Monounsaturated fat (g/day)": "20", "Carbohydrate (g/day) [At least]": "184", "Free sugars (g/day) [Less than]": "18", "Salt (g/day) [Less than]": "3.0", "Dietary fibre (g/day)": "15 (4y) / 20 (5–6y)"},
    ("7-10", "Males"):   {"Energy (MJ/day)": "7.6",  "Energy (kcal/day)": "1817", "Protein (g/day)": "28.3", "Fat (g/day) [Less than]": "71", "Saturated fat (g/day) [Less than]": "22", "Polyunsaturated fat (g/day)": "13", "Monounsaturated fat (g/day)": "26", "Carbohydrate (g/day) [At least]": "242", "Free sugars (g/day) [Less than]": "24", "Salt (g/day) [Less than]": "5.0", "Dietary fibre (g/day)": "20"},
    ("7-10", "Females"): {"Energy (MJ/day)": "7.1",  "Energy (kcal/day)": "1703", "Protein (g/day)": "28.3", "Fat (g/day) [Less than]": "66", "Saturated fat (g/day) [Less than]": "21", "Polyunsaturated fat (g/day)": "12", "Monounsaturated fat (g/day)": "25", "Carbohydrate (g/day) [At least]": "227", "Free sugars (g/day) [Less than]": "23", "Salt (g/day) [Less than]": "5.0", "Dietary fibre (g/day)": "20"},
    ("11-14", "Males"):  {"Energy (MJ/day)": "10.5", "Energy (kcal/day)": "2500", "Protein (g/day)": "42.1", "Fat (g/day) [Less than]": "97", "Saturated fat (g/day) [Less than]": "31", "Polyunsaturated fat (g/day)": "18", "Monounsaturated fat (g/day)": "36", "Carbohydrate (g/day) [At least]": "333", "Free sugars (g/day) [Less than]": "33", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "25"},
    ("11-14", "Females"):{"Energy (MJ/day)": "8.4",  "Energy (kcal/day)": "2000", "Protein (g/day)": "41.2", "Fat (g/day) [Less than]": "78", "Saturated fat (g/day) [Less than]": "24", "Polyunsaturated fat (g/day)": "14", "Monounsaturated fat (g/day)": "29", "Carbohydrate (g/day) [At least]": "267", "Free sugars (g/day) [Less than]": "27", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "25"},
    ("15-18", "Males"):  {"Energy (MJ/day)": "10.5", "Energy (kcal/day)": "2500", "Protein (g/day)": "55.2", "Fat (g/day) [Less than]": "97", "Saturated fat (g/day) [Less than]": "31", "Polyunsaturated fat (g/day)": "18", "Monounsaturated fat (g/day)": "36", "Carbohydrate (g/day) [At least]": "333", "Free sugars (g/day) [Less than]": "33", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "30"},
    ("15-18", "Females"):{"Energy (MJ/day)": "8.4",  "Energy (kcal/day)": "2000", "Protein (g/day)": "45.0", "Fat (g/day) [Less than]": "78", "Saturated fat (g/day) [Less than]": "24", "Polyunsaturated fat (g/day)": "14", "Monounsaturated fat (g/day)": "29", "Carbohydrate (g/day) [At least]": "267", "Free sugars (g/day) [Less than]": "27", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "30"},
    ("19-64", "Males"):  {"Energy (MJ/day)": "10.5", "Energy (kcal/day)": "2500", "Protein (g/day)": "55.5", "Fat (g/day) [Less than]": "97", "Saturated fat (g/day) [Less than]": "31", "Polyunsaturated fat (g/day)": "18", "Monounsaturated fat (g/day)": "36", "Carbohydrate (g/day) [At least]": "333", "Free sugars (g/day) [Less than]": "33", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "30"},
    ("19-64", "Females"):{"Energy (MJ/day)": "8.4",  "Energy (kcal/day)": "2000", "Protein (g/day)": "45.0", "Fat (g/day) [Less than]": "78", "Saturated fat (g/day) [Less than]": "24", "Polyunsaturated fat (g/day)": "14", "Monounsaturated fat (g/day)": "29", "Carbohydrate (g/day) [At least]": "267", "Free sugars (g/day) [Less than]": "27", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "30"},
    ("65-74", "Males"):  {"Energy (MJ/day)": "9.8",  "Energy (kcal/day)": "2342", "Protein (g/day)": "53.3", "Fat (g/day) [Less than]": "91", "Saturated fat (g/day) [Less than]": "29", "Polyunsaturated fat (g/day)": "17", "Monounsaturated fat (g/day)": "34", "Carbohydrate (g/day) [At least]": "312", "Free sugars (g/day) [Less than]": "31", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "30"},
    ("65-74", "Females"):{"Energy (MJ/day)": "8.0",  "Energy (kcal/day)": "1912", "Protein (g/day)": "46.5", "Fat (g/day) [Less than]": "74", "Saturated fat (g/day) [Less than]": "23", "Polyunsaturated fat (g/day)": "14", "Monounsaturated fat (g/day)": "28", "Carbohydrate (g/day) [At least]": "255", "Free sugars (g/day) [Less than]": "26", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "30"},
    ("75+", "Males"):    {"Energy (MJ/day)": "9.6",  "Energy (kcal/day)": "2294", "Protein (g/day)": "53.3", "Fat (g/day) [Less than]": "89", "Saturated fat (g/day) [Less than]": "28", "Polyunsaturated fat (g/day)": "17", "Monounsaturated fat (g/day)": "33", "Carbohydrate (g/day) [At least]": "306", "Free sugars (g/day) [Less than]": "31", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "30"},
    ("75+", "Females"):  {"Energy (MJ/day)": "7.7",  "Energy (kcal/day)": "1840", "Protein (g/day)": "46.5", "Fat (g/day) [Less than]": "72", "Saturated fat (g/day) [Less than]": "23", "Polyunsaturated fat (g/day)": "13", "Monounsaturated fat (g/day)": "27", "Carbohydrate (g/day) [At least]": "245", "Free sugars (g/day) [Less than]": "25", "Salt (g/day) [Less than]": "6.0", "Dietary fibre (g/day)": "30"},
}

# Table 3 & Table 4: Vitamins
VITAMINS = {
    ("1", "Males"):      {"Vitamin A (µg/day)": 400, "Thiamin (mg/day)": 0.3, "Riboflavin (mg/day)": 0.6, "Niacin equivalent (mg/day)": 5.0,  "Vitamin B6 (mg/day)": 0.7, "Vitamin B12 (µg/day)": 0.5, "Folate (µg/day)": 70,  "Vitamin C (mg/day)": 30, "Vitamin D (µg/day)": 10},
    ("1", "Females"):    {"Vitamin A (µg/day)": 400, "Thiamin (mg/day)": 0.3, "Riboflavin (mg/day)": 0.6, "Niacin equivalent (mg/day)": 4.7,  "Vitamin B6 (mg/day)": 0.7, "Vitamin B12 (µg/day)": 0.5, "Folate (µg/day)": 70,  "Vitamin C (mg/day)": 30, "Vitamin D (µg/day)": 10},
    ("2-3", "Males"):    {"Vitamin A (µg/day)": 400, "Thiamin (mg/day)": 0.4, "Riboflavin (mg/day)": 0.6, "Niacin equivalent (mg/day)": 7.2,  "Vitamin B6 (mg/day)": 0.7, "Vitamin B12 (µg/day)": 0.5, "Folate (µg/day)": 70,  "Vitamin C (mg/day)": 30, "Vitamin D (µg/day)": 10},
    ("2-3", "Females"):  {"Vitamin A (µg/day)": 400, "Thiamin (mg/day)": 0.4, "Riboflavin (mg/day)": 0.6, "Niacin equivalent (mg/day)": 6.6,  "Vitamin B6 (mg/day)": 0.7, "Vitamin B12 (µg/day)": 0.5, "Folate (µg/day)": 70,  "Vitamin C (mg/day)": 30, "Vitamin D (µg/day)": 10},
    ("4-6", "Males"):    {"Vitamin A (µg/day)": 400, "Thiamin (mg/day)": 0.6, "Riboflavin (mg/day)": 0.8, "Niacin equivalent (mg/day)": 9.8,  "Vitamin B6 (mg/day)": 0.9, "Vitamin B12 (µg/day)": 0.8, "Folate (µg/day)": 100, "Vitamin C (mg/day)": 30, "Vitamin D (µg/day)": 10},
    ("4-6", "Females"):  {"Vitamin A (µg/day)": 400, "Thiamin (mg/day)": 0.6, "Riboflavin (mg/day)": 0.8, "Niacin equivalent (mg/day)": 9.1,  "Vitamin B6 (mg/day)": 0.9, "Vitamin B12 (µg/day)": 0.8, "Folate (µg/day)": 100, "Vitamin C (mg/day)": 30, "Vitamin D (µg/day)": 10},
    ("7-10", "Males"):   {"Vitamin A (µg/day)": 500, "Thiamin (mg/day)": 0.7, "Riboflavin (mg/day)": 1.0, "Niacin equivalent (mg/day)": 12.0, "Vitamin B6 (mg/day)": 1.0, "Vitamin B12 (µg/day)": 1.0, "Folate (µg/day)": 150, "Vitamin C (mg/day)": 30, "Vitamin D (µg/day)": 10},
    ("7-10", "Females"): {"Vitamin A (µg/day)": 500, "Thiamin (mg/day)": 0.7, "Riboflavin (mg/day)": 1.0, "Niacin equivalent (mg/day)": 11.2, "Vitamin B6 (mg/day)": 1.0, "Vitamin B12 (µg/day)": 1.0, "Folate (µg/day)": 150, "Vitamin C (mg/day)": 30, "Vitamin D (µg/day)": 10},
    ("11-14", "Males"):  {"Vitamin A (µg/day)": 600, "Thiamin (mg/day)": 1.0, "Riboflavin (mg/day)": 1.2, "Niacin equivalent (mg/day)": 16.5, "Vitamin B6 (mg/day)": 1.2, "Vitamin B12 (µg/day)": 1.2, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 35, "Vitamin D (µg/day)": 10},
    ("11-14", "Females"):{"Vitamin A (µg/day)": 600, "Thiamin (mg/day)": 0.8, "Riboflavin (mg/day)": 1.1, "Niacin equivalent (mg/day)": 13.2, "Vitamin B6 (mg/day)": 1.0, "Vitamin B12 (µg/day)": 1.2, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 35, "Vitamin D (µg/day)": 10},
    ("15-18", "Males"):  {"Vitamin A (µg/day)": 700, "Thiamin (mg/day)": 1.0, "Riboflavin (mg/day)": 1.3, "Niacin equivalent (mg/day)": 16.5, "Vitamin B6 (mg/day)": 1.5, "Vitamin B12 (µg/day)": 1.5, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 40, "Vitamin D (µg/day)": 10},
    ("15-18", "Females"):{"Vitamin A (µg/day)": 600, "Thiamin (mg/day)": 0.8, "Riboflavin (mg/day)": 1.1, "Niacin equivalent (mg/day)": 13.2, "Vitamin B6 (mg/day)": 1.2, "Vitamin B12 (µg/day)": 1.5, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 40, "Vitamin D (µg/day)": 10},
    ("19-64", "Males"):  {"Vitamin A (µg/day)": 700, "Thiamin (mg/day)": 1.0, "Riboflavin (mg/day)": 1.3, "Niacin equivalent (mg/day)": 16.5, "Vitamin B6 (mg/day)": 1.4, "Vitamin B12 (µg/day)": 1.5, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 40, "Vitamin D (µg/day)": 10},
    ("19-64", "Females"):{"Vitamin A (µg/day)": 600, "Thiamin (mg/day)": 0.8, "Riboflavin (mg/day)": 1.1, "Niacin equivalent (mg/day)": 13.2, "Vitamin B6 (mg/day)": 1.2, "Vitamin B12 (µg/day)": 1.5, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 40, "Vitamin D (µg/day)": 10},
    ("65-74", "Males"):  {"Vitamin A (µg/day)": 700, "Thiamin (mg/day)": 0.9, "Riboflavin (mg/day)": 1.3, "Niacin equivalent (mg/day)": 15.5, "Vitamin B6 (mg/day)": 1.4, "Vitamin B12 (µg/day)": 1.5, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 40, "Vitamin D (µg/day)": 10},
    ("65-74", "Females"):{"Vitamin A (µg/day)": 600, "Thiamin (mg/day)": 0.8, "Riboflavin (mg/day)": 1.1, "Niacin equivalent (mg/day)": 12.6, "Vitamin B6 (mg/day)": 1.2, "Vitamin B12 (µg/day)": 1.5, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 40, "Vitamin D (µg/day)": 10},
    ("75+", "Males"):    {"Vitamin A (µg/day)": 700, "Thiamin (mg/day)": 0.9, "Riboflavin (mg/day)": 1.3, "Niacin equivalent (mg/day)": 15.1, "Vitamin B6 (mg/day)": 1.4, "Vitamin B12 (µg/day)": 1.5, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 40, "Vitamin D (µg/day)": 10},
    ("75+", "Females"):  {"Vitamin A (µg/day)": 600, "Thiamin (mg/day)": 0.7, "Riboflavin (mg/day)": 1.1, "Niacin equivalent (mg/day)": 12.1, "Vitamin B6 (mg/day)": 1.2, "Vitamin B12 (µg/day)": 1.5, "Folate (µg/day)": 200, "Vitamin C (mg/day)": 40, "Vitamin D (µg/day)": 10},
}

# Table 5 & Table 6: Minerals
MINERALS = {
    ("1", "Males"):      {"Iron (mg/day)": "6.9",  "Calcium (mg/day)": 350,  "Magnesium (mg/day)": 85,  "Potassium (mg/day)": 800,  "Zinc (mg/day)": 5.0, "Copper (mg/day)": 0.4, "Iodine (µg/day)": 70,  "Selenium (µg/day)": 15, "Phosphorus (mg/day)": 270, "Chloride (mg/day)": 800,  "Sodium (g/day)": 0.8},
    ("1", "Females"):    {"Iron (mg/day)": "6.9",  "Calcium (mg/day)": 350,  "Magnesium (mg/day)": 85,  "Potassium (mg/day)": 800,  "Zinc (mg/day)": 5.0, "Copper (mg/day)": 0.4, "Iodine (µg/day)": 70,  "Selenium (µg/day)": 15, "Phosphorus (mg/day)": 270, "Chloride (mg/day)": 800,  "Sodium (g/day)": 0.8},
    ("2-3", "Males"):    {"Iron (mg/day)": "6.9",  "Calcium (mg/day)": 350,  "Magnesium (mg/day)": 85,  "Potassium (mg/day)": 800,  "Zinc (mg/day)": 5.0, "Copper (mg/day)": 0.4, "Iodine (µg/day)": 70,  "Selenium (µg/day)": 15, "Phosphorus (mg/day)": 270, "Chloride (mg/day)": 800,  "Sodium (g/day)": 0.8},
    ("2-3", "Females"):  {"Iron (mg/day)": "6.9",  "Calcium (mg/day)": 350,  "Magnesium (mg/day)": 85,  "Potassium (mg/day)": 800,  "Zinc (mg/day)": 5.0, "Copper (mg/day)": 0.4, "Iodine (µg/day)": 70,  "Selenium (µg/day)": 15, "Phosphorus (mg/day)": 270, "Chloride (mg/day)": 800,  "Sodium (g/day)": 0.8},
    ("4-6", "Males"):    {"Iron (mg/day)": "6.1",  "Calcium (mg/day)": 450,  "Magnesium (mg/day)": 120, "Potassium (mg/day)": 1100, "Zinc (mg/day)": 6.5, "Copper (mg/day)": 0.6, "Iodine (µg/day)": 100, "Selenium (µg/day)": 20, "Phosphorus (mg/day)": 350, "Chloride (mg/day)": 1100, "Sodium (g/day)": 1.2},
    ("4-6", "Females"):  {"Iron (mg/day)": "6.1",  "Calcium (mg/day)": 450,  "Magnesium (mg/day)": 120, "Potassium (mg/day)": 1100, "Zinc (mg/day)": 6.5, "Copper (mg/day)": 0.6, "Iodine (µg/day)": 100, "Selenium (µg/day)": 20, "Phosphorus (mg/day)": 350, "Chloride (mg/day)": 1100, "Sodium (g/day)": 1.2},
    ("7-10", "Males"):   {"Iron (mg/day)": "8.7",  "Calcium (mg/day)": 550,  "Magnesium (mg/day)": 200, "Potassium (mg/day)": 2000, "Zinc (mg/day)": 7.0, "Copper (mg/day)": 0.7, "Iodine (µg/day)": 110, "Selenium (µg/day)": 30, "Phosphorus (mg/day)": 450, "Chloride (mg/day)": 1800, "Sodium (g/day)": 2.0},
    ("7-10", "Females"): {"Iron (mg/day)": "8.7",  "Calcium (mg/day)": 550,  "Magnesium (mg/day)": 200, "Potassium (mg/day)": 2000, "Zinc (mg/day)": 7.0, "Copper (mg/day)": 0.7, "Iodine (µg/day)": 110, "Selenium (µg/day)": 30, "Phosphorus (mg/day)": 450, "Chloride (mg/day)": 1800, "Sodium (g/day)": 2.0},
    ("11-14", "Males"):  {"Iron (mg/day)": "11.3", "Calcium (mg/day)": 1000, "Magnesium (mg/day)": 280, "Potassium (mg/day)": 3100, "Zinc (mg/day)": 9.0, "Copper (mg/day)": 0.8, "Iodine (µg/day)": 130, "Selenium (µg/day)": 45, "Phosphorus (mg/day)": 775, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("11-14", "Females"):{"Iron (mg/day)": "14.8", "Calcium (mg/day)": 800,  "Magnesium (mg/day)": 280, "Potassium (mg/day)": 3100, "Zinc (mg/day)": 9.0, "Copper (mg/day)": 0.8, "Iodine (µg/day)": 130, "Selenium (µg/day)": 45, "Phosphorus (mg/day)": 625, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("15-18", "Males"):  {"Iron (mg/day)": "11.3", "Calcium (mg/day)": 1000, "Magnesium (mg/day)": 300, "Potassium (mg/day)": 3500, "Zinc (mg/day)": 9.5, "Copper (mg/day)": 1.0, "Iodine (µg/day)": 140, "Selenium (µg/day)": 70, "Phosphorus (mg/day)": 775, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("15-18", "Females"):{"Iron (mg/day)": "14.8", "Calcium (mg/day)": 800,  "Magnesium (mg/day)": 300, "Potassium (mg/day)": 3500, "Zinc (mg/day)": 7.0, "Copper (mg/day)": 1.0, "Iodine (µg/day)": 140, "Selenium (µg/day)": 60, "Phosphorus (mg/day)": 625, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("19-64", "Males"):  {"Iron (mg/day)": "8.7",  "Calcium (mg/day)": 700,  "Magnesium (mg/day)": 300, "Potassium (mg/day)": 3500, "Zinc (mg/day)": 9.5, "Copper (mg/day)": 1.2, "Iodine (µg/day)": 140, "Selenium (µg/day)": 75, "Phosphorus (mg/day)": 550, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("19-64", "Females"):{"Iron (mg/day)": "14.8 (19–50y) / 8.7 (50–64y)", "Calcium (mg/day)": 700, "Magnesium (mg/day)": 270, "Potassium (mg/day)": 3500, "Zinc (mg/day)": 7.0, "Copper (mg/day)": 1.2, "Iodine (µg/day)": 140, "Selenium (µg/day)": 60, "Phosphorus (mg/day)": 550, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("65-74", "Males"):  {"Iron (mg/day)": "8.7",  "Calcium (mg/day)": 700,  "Magnesium (mg/day)": 300, "Potassium (mg/day)": 3500, "Zinc (mg/day)": 9.5, "Copper (mg/day)": 1.2, "Iodine (µg/day)": 140, "Selenium (µg/day)": 75, "Phosphorus (mg/day)": 550, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("65-74", "Females"):{"Iron (mg/day)": "8.7",  "Calcium (mg/day)": 700,  "Magnesium (mg/day)": 270, "Potassium (mg/day)": 3500, "Zinc (mg/day)": 7.0, "Copper (mg/day)": 1.2, "Iodine (µg/day)": 140, "Selenium (µg/day)": 60, "Phosphorus (mg/day)": 550, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("75+", "Males"):    {"Iron (mg/day)": "8.7",  "Calcium (mg/day)": 700,  "Magnesium (mg/day)": 300, "Potassium (mg/day)": 3500, "Zinc (mg/day)": 9.5, "Copper (mg/day)": 1.2, "Iodine (µg/day)": 140, "Selenium (µg/day)": 75, "Phosphorus (mg/day)": 550, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
    ("75+", "Females"):  {"Iron (mg/day)": "8.7",  "Calcium (mg/day)": 700,  "Magnesium (mg/day)": 270, "Potassium (mg/day)": 3500, "Zinc (mg/day)": 7.0, "Copper (mg/day)": 1.2, "Iodine (µg/day)": 140, "Selenium (µg/day)": 60, "Phosphorus (mg/day)": 550, "Chloride (mg/day)": 2500, "Sodium (g/day)": 2.4},
}


# -----------------------------------------------------------------------------
# App UI
# -----------------------------------------------------------------------------

st.title("🥗 UK Government Dietary Recommendations")
st.caption(
    "Based on Public Health England's *Government Dietary Recommendations* (August 2016), "
    "incorporating COMA and SACN guidance for the general population."
)

# Sidebar Inputs
st.sidebar.header("Your Details")
age = st.sidebar.number_input("Age (years)", min_value=1, max_value=110, value=30, step=1)
sex = st.sidebar.radio("Sex", options=["Males", "Females"], horizontal=True)

bracket = get_age_bracket(age)
macro_profile = dict(MACROS[(bracket, sex)])
vit_profile = dict(VITAMINS[(bracket, sex)])
min_profile = dict(MINERALS[(bracket, sex)])

# Apply exact age-specific values where a bracket splits
if bracket == "4-6":
    macro_profile["Dietary fibre (g/day)"] = "15" if age == 4 else "20"
if bracket == "19-64" and sex == "Females":
    min_profile["Iron (mg/day)"] = "14.8" if age <= 50 else "8.7"

st.subheader(f"Nutritional Profile: {sex[:-1]} • Age {age} (Bracket: {bracket} years)")

# Headline Metrics
m1, m2, m3, m4 = st.columns(4)
m1.metric("Daily Energy", f"{macro_profile['Energy (kcal/day)']} kcal", f"{macro_profile['Energy (MJ/day)']} MJ/day")
m2.metric("Protein", f"{macro_profile['Protein (g/day)']} g/day")
m3.metric("Max Salt", f"{macro_profile['Salt (g/day) [Less than]']} g/day")
m4.metric("Vitamin D", f"{vit_profile['Vitamin D (µg/day)']} µg/day")

st.divider()

# Tabs for detailed tables
tab_macros, tab_vitamins, tab_minerals, tab_notes = st.tabs(
    ["⚡ Energy & Macronutrients", "💊 Vitamins", "🧂 Minerals", "📝 Guidance & Notes"]
)

with tab_macros:
    macro_df = pd.DataFrame(
        list(macro_profile.items()), columns=["Nutrient", "Daily Recommendation"]
    )
    st.dataframe(macro_df, use_container_width=True, hide_index=True)

with tab_vitamins:
    vit_df = pd.DataFrame(
        list(vit_profile.items()), columns=["Vitamin", "Daily Recommendation"]
    )
    st.dataframe(vit_df, use_container_width=True, hide_index=True)

with tab_minerals:
    min_df = pd.DataFrame(
        list(min_profile.items()), columns=["Mineral", "Daily Recommendation"]
    )
    st.dataframe(min_df, use_container_width=True, hide_index=True)

with tab_notes:
    st.markdown("#### Personalized Notes & Supplement Guidance")
    notes = []

    if age < 2:
        notes.append(
            "**Free sugars & Fibre:** No formal recommendation is made for free sugars or dietary fibre for children under 2 years."
        )
    if age < 5:
        notes.append(
            "**Vitamins A, C & D:** Children aged 6 months to 5 years are recommended a daily vitamin supplement containing vitamins A, C, and D (unless receiving 500ml or more of infant formula per day)."
        )
    else:
        notes.append(
            "**Vitamin D:** Everyone aged 5 and above should consider taking a daily 10µg vitamin D supplement, particularly during autumn and winter (or year-round if you have little sunshine exposure or dark skin)."
        )

    if sex == "Females" and 11 <= age <= 50:
        notes.append(
            "**Iron:** The iron recommendation for women aged 11–50 years may be insufficient for those with high menstrual losses, where iron supplements may be the most practical way to meet requirements."
        )
    if sex == "Females" and 15 <= age <= 50:
        notes.append(
            "**Folate / Folic Acid:** Women of childbearing age are recommended to take a 400µg folic acid supplement daily until the 12th week of pregnancy."
        )
    if 11 <= age <= 64:
        notes.append(
            "**Energy Cap:** Figures for ages 11–64 are capped at 10.5 MJ (2500 kcal)/day for males and 8.4 MJ (2000 kcal)/day for females to help address overweight and obesity."
        )

    for n in notes:
        st.info(n)

    st.caption(
        "Note: These recommendations apply to the general population. "
        "Anyone with a medical condition seeking dietary advice should consult their GP or a registered dietitian."
    )
