# dietary-recommendations
# UK Government Dietary Recommendations (Streamlit App)

An interactive Streamlit web app that generates a personalized daily nutritional profile by age and sex based on Public Health England's *Government Dietary Recommendations* (August 2016, COMA/SACN).

## Features
- Age and sex selector with automatic age-bracket mapping (including 4y vs. 5–6y fibre and 19–50y vs. 50–64y iron splits)
- Headline metrics for energy, protein, max salt, and vitamin D
- Tabbed breakdowns for **Energy & Macronutrients**, **Vitamins**, **Minerals**, and **Guidance & Notes**

## Run Locally

```bash
git clone <your-repo-url>
cd uk-dietary-recommendations-app
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
