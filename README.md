# Rental Clause Coach

Live app: https://rental-clause-coach.streamlit.app

Check a rental agreement clause for risk, hear the advice in Kannada, Hindi, Tamil or Telugu,
and practise negotiating with an AI landlord. Not legal advice.

## Sarvam products
- Sarvam 105B: risk check, landlord and coach
- Sarvam Translate (Mayura as fallback): English to Kannada, Hindi, Tamil or Telugu
- Bulbul v3: speech in the chosen language
- Saaras v3: voice replies in your language
- Upload an agreement PDF to find risky clauses (Sarvam 105B)

## Run
1. Install the packages:
   ```
   pip install sarvamai streamlit pypdf
   ```
2. Create a `.env` file containing `SARVAM_API_KEY=your_key`
3. Start the app:
   ```
   python -m streamlit run ui.py
   ```

