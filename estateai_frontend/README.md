# EstateAI – Streamlit Frontend

A six-page Streamlit demonstration app for property discovery, rule-based valuation, comparison and recommendations in Karnataka.

## Run on Windows

1. Extract this folder and open it in VS Code.
2. Open the terminal in the `estateai_frontend` project root (the folder containing `app.py`).
3. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

5. Start the application:

   ```powershell
   streamlit run app.py
   ```

6. Open `http://localhost:8501` if it does not open automatically.

## Pages included

- Home dashboard with headline metrics, featured listings and a city chart
- Property Discovery with filters, listing cards and an interactive map
- Property Details with specifications, amenities and price comparison
- AI Valuation with a property input form and transparent factor explanation
- Property Comparison for up to three selected properties
- AI Recommendations using the included preference scoring function

## Project structure

```text
estateai_frontend/
├── app.py
├── config.py
├── mock_api.py
├── requirements.txt
├── pages/
│   ├── 1_Home.py
│   ├── 2_Property_Discovery.py
│   ├── 3_Property_Details.py
│   ├── 4_AI_Valuation.py
│   ├── 5_Property_Comparison.py
│   └── 6_AI_Recommendations.py
├── utils/
│   └── helpers.py
├── assets/
│   └── style.css
└── .streamlit/
    └── config.toml
```

## Important project limitation

The included listings, locality rates, transit points and valuation results are demonstration data. The current valuation is a transparent rule-based calculation, not a trained machine-learning model. No database or live property API is connected. Do not use these outputs for financial decisions.
