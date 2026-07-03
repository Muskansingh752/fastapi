import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/predict" 

st.title("Insurance Premium Category Predictor")
st.markdown("Enter your details below:")

# Input fields
age = st.number_input("Age", min_value=1, max_value=119, value=30)
weight = st.number_input("Weight (kg)", min_value=1.0, value=65.0)
height = st.number_input("Height (m)", min_value=0.5, max_value=2.5, value=1.7)
income_lpa = st.number_input("Annual Income (LPA)", min_value=0.1, value=10.0)
smoker = st.selectbox("Are you a smoker?", options=[True, False])
city = st.text_input("City", value="Mumbai")
occupation = st.selectbox(
    "Occupation",
    ['retired', 'freelancer', 'student', 'government_job', 'business_owner', 'unemployed', 'private_job']
)

if st.button("Predict Premium Category"):
    input_data = {
        "age": age,
        "weight": weight,
        "height": height,
        "income_lpa": income_lpa,
        "smoker": smoker,
        "city": city,
        "occupation": occupation
    }

    try:
        response = requests.post(API_URL, json=input_data)

        # Check for HTTP 200 Success FIRST
        if response.status_code == 200:
            result = response.json()

            # Now check if the key we actually want is in the dictionary
            if "predicted_category" in result:
                st.success(f"Predicted Insurance Premium Category: **{result['predicted_category']}**")
                
                # Using .get() prevents crashes if these keys don't exist in your FastAPI response yet
                if result.get("confidence"):
                    st.write("🔍 Confidence:", result.get("confidence"))
                if result.get("class_probabilities"):
                    st.write("📊 Class Probabilities:")
                    st.json(result.get("class_probabilities"))
            else:
                # Catch-all just in case FastAPI sends a different successful structure
                st.warning("API succeeded, but couldn't find 'predicted_category' in the response.")
                st.write("Raw response:", result)

        else:
            st.error(f"API Error: {response.status_code}")
            st.write(response.text)

    except requests.exceptions.ConnectionError:
        st.error("❌ Could not connect to the FastAPI server. Make sure it's running.")