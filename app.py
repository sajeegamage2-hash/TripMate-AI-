
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="TripMate AI",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ TripMate AI")
st.subheader("Your Smart Sri Lankan Travel Planner")

st.write("Discover beautiful places in Sri Lanka!")

# Travel dataset
data = {
    "Destination": [
        "Ella", "Kandy", "Galle",
        "Sigiriya", "Nuwara Eliya",
        "Mirissa", "Anuradhapura"
    ],
    "Category": [
        "Nature", "Culture", "Beach",
        "History", "Nature", "Beach", "History"
    ],
    "Average_Cost": [
        15000, 12000, 18000,
        20000, 16000, 17000, 14000
    ],
    "Popularity": [9, 8, 8, 9, 7, 9, 7]
}

df = pd.DataFrame(data)

st.divider()

st.header("Plan Your Journey")

budget = st.number_input(
    "Your budget (LKR)",
    min_value=1000,
    value=20000,
    step=1000
)

preference = st.selectbox(
    "Choose your travel preference",
    ["Nature", "Beach", "Culture", "History"]
)

if st.button("Find Destinations"):

    results = df[
        (df["Average_Cost"] <= budget) &
        (df["Category"] == preference)
    ]

    st.subheader("Your Recommendations")

    if results.empty:
        st.warning("No matching destinations found.")
    else:
        for _, place in results.iterrows():
            st.success(
                f"{place['Destination']} - "
                f"Estimated sample cost: LKR "
                f"{place['Average_Cost']:,}"
            )
