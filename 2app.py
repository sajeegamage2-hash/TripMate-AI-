import streamlit as st
import pandas as pd
from datetime import date, timedelta
import requests

st.set_page_config(
    page_title="TripMate AI",
    page_icon="✈️",
    layout="wide"
)

# -------------------- SAMPLE DATA --------------------
# These are illustrative planning estimates, not live hotel quotes or bookings.
destinations = pd.DataFrame([
    {"Destination": "Mirissa", "Category": "Beach", "Average_Daily_Cost": 6500, "Popularity": 9,
     "Attractions": ["Mirissa Beach", "Coconut Tree Hill", "Secret Beach", "Weligama Bay"],
     "Hotel": "Sample guesthouse / budget hotel", "Hotel_Nightly_Rate": 18000,
     "Hotel_Note": "Illustrative rate for one room; confirm room capacity and current prices."},
    {"Destination": "Galle", "Category": "Beach", "Average_Daily_Cost": 7000, "Popularity": 8,
     "Attractions": ["Galle Fort", "Unawatuna Beach", "Jungle Beach", "Japanese Peace Pagoda"],
     "Hotel": "Sample family hotel", "Hotel_Nightly_Rate": 24000,
     "Hotel_Note": "Illustrative rate for one room; confirm room capacity and current prices."},
    {"Destination": "Hikkaduwa", "Category": "Beach", "Average_Daily_Cost": 6000, "Popularity": 8,
     "Attractions": ["Hikkaduwa Beach", "Coral Sanctuary area", "Seenigama Temple", "Narigama Beach"],
     "Hotel": "Sample guesthouse / budget hotel", "Hotel_Nightly_Rate": 19000,
     "Hotel_Note": "Illustrative rate for one room; confirm room capacity and current prices."},
    {"Destination": "Ella", "Category": "Nature", "Average_Daily_Cost": 6000, "Popularity": 9,
     "Attractions": ["Nine Arch Bridge", "Little Adam's Peak", "Ravana Falls", "Ella town"],
     "Hotel": "Sample guesthouse", "Hotel_Nightly_Rate": 20000,
     "Hotel_Note": "Illustrative rate for one room; confirm room capacity and current prices."},
    {"Destination": "Nuwara Eliya", "Category": "Nature", "Average_Daily_Cost": 6500, "Popularity": 7,
     "Attractions": ["Gregory Lake", "Victoria Park", "Pedro Tea Estate", "Hakgala area"],
     "Hotel": "Sample family stay", "Hotel_Nightly_Rate": 22000,
     "Hotel_Note": "Illustrative rate for one room; confirm room capacity and current prices."},
    {"Destination": "Kandy", "Category": "Culture", "Average_Daily_Cost": 5500, "Popularity": 8,
     "Attractions": ["Temple of the Tooth area", "Kandy Lake", "Peradeniya Botanical Gardens", "Bahirawakanda"],
     "Hotel": "Sample city hotel", "Hotel_Nightly_Rate": 21000,
     "Hotel_Note": "Illustrative rate for one room; confirm room capacity and current prices."},
    {"Destination": "Sigiriya", "Category": "History", "Average_Daily_Cost": 7000, "Popularity": 9,
     "Attractions": ["Sigiriya Rock Fortress", "Pidurangala Rock", "Dambulla Cave Temple", "Hiriwadunna"],
     "Hotel": "Sample lodge", "Hotel_Nightly_Rate": 23000,
     "Hotel_Note": "Illustrative rate for one room; confirm room capacity and current prices."},
    {"Destination": "Anuradhapura", "Category": "History", "Average_Daily_Cost": 5000, "Popularity": 7,
     "Attractions": ["Ruwanwelisaya", "Jaya Sri Maha Bodhi", "Abhayagiri", "Isurumuniya"],
     "Hotel": "Sample guesthouse", "Hotel_Nightly_Rate": 17000,
     "Hotel_Note": "Illustrative rate for one room; confirm room capacity and current prices."},
])

# Approximate coordinates used only to request a weather forecast.
COORDS = {
    "Mirissa": (5.9485, 80.4716),
    "Galle": (6.0535, 80.2210),
    "Hikkaduwa": (6.1395, 80.1037),
    "Ella": (6.8667, 81.0466),
    "Nuwara Eliya": (6.9497, 80.7891),
    "Kandy": (7.2906, 80.6337),
    "Sigiriya": (7.9570, 80.7603),
    "Anuradhapura": (8.3114, 80.4037),
}

def get_weather(destination, start_day, end_day):
    """Fetch a forecast when dates are within Open-Meteo's available forecast window."""
    today = date.today()
    if start_day < today or end_day < today:
        return None, "Choose today or a future date to request a forecast."
    if (end_day - today).days > 15:
        return None, "A reliable daily forecast is not available this far ahead. Check the forecast closer to your trip."
    lat, lon = COORDS[destination]
    try:
        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code",
                "timezone": "Asia/Colombo",
                "start_date": start_day.isoformat(),
                "end_date": end_day.isoformat(),
            },
            timeout=12,
        )
        response.raise_for_status()
        return response.json().get("daily"), None
    except requests.RequestException:
        return None, "Live weather could not be loaded. Please check again later."

def weather_description(code):
    if code == 0:
        return "Clear"
    if code in (1, 2, 3):
        return "Mainly clear / cloudy"
    if code in (45, 48):
        return "Fog"
    if code in (51, 53, 55, 56, 57):
        return "Drizzle"
    if code in (61, 63, 65, 66, 67):
        return "Rain"
    if code in (71, 73, 75, 77):
        return "Snow / ice"
    if code in (80, 81, 82):
        return "Rain showers"
    if code in (95, 96, 99):
        return "Thunderstorms"
    return "Variable conditions"

# -------------------- PAGE --------------------
st.title("✈️ TripMate AI")
st.subheader("Your Smart Sri Lankan Travel Planner")
st.write("Plan destinations, accommodation estimates, weather and activities in one place.")

st.info(
    "Planning note: hotel rates and daily activity costs below are sample estimates for a student project. "
    "They are not live prices, confirmed availability or bookings. Check directly with each property before travelling."
)

st.header("1. Tell us about your trip")
col1, col2 = st.columns(2)
with col1:
    start_location = st.text_input("Starting location", value="Ratnapura")
    start_date = st.date_input("Trip start date", value=date.today() + timedelta(days=7), min_value=date.today())
    travellers = st.number_input("Number of travellers", min_value=1, max_value=30, value=7, step=1)
with col2:
    end_date = st.date_input("Trip end date", value=date.today() + timedelta(days=9), min_value=date.today())
    total_budget = st.number_input("Total trip budget (LKR)", min_value=1000, value=200000, step=5000)
    preference = st.selectbox("Travel preference", ["Beach", "Nature", "Culture", "History", "Any"])

if end_date < start_date:
    st.error("The end date must be the same as or later than the start date.")
    st.stop()

nights = (end_date - start_date).days
trip_days = nights + 1
st.caption(f"Trip length: {trip_days} day(s) / {nights} night(s) · {travellers} traveller(s) · Total budget: LKR {total_budget:,.0f}")

st.header("2. Find destinations that fit your budget")
if st.button("Plan my trip", type="primary", use_container_width=True):
    st.session_state["trip_search"] = True

if st.session_state.get("trip_search", False):
    candidates = destinations.copy()
    if preference != "Any":
        candidates = candidates[candidates["Category"] == preference]

    # One illustrative room per up to four guests. Actual room configuration must be confirmed.
    rooms_needed = max(1, (int(travellers) + 3) // 4)
    candidates["Estimated_Hotel_Total"] = candidates["Hotel_Nightly_Rate"] * nights * rooms_needed
    candidates["Estimated_Activities_Transport"] = candidates["Average_Daily_Cost"] * trip_days * int(travellers)
    candidates["Estimated_Trip_Total"] = candidates["Estimated_Hotel_Total"] + candidates["Estimated_Activities_Transport"]
    candidates["Within_Budget"] = candidates["Estimated_Trip_Total"] <= total_budget
    candidates = candidates.sort_values(["Within_Budget", "Popularity"], ascending=[False, False])

    st.subheader("Destination recommendations")
    affordable = candidates[candidates["Within_Budget"]]
    if affordable.empty:
        st.warning("No sample destination estimate fits this budget. Try a higher budget, fewer nights, or a different preference.")
    else:
        st.success(f"{len(affordable)} destination(s) have sample estimates within your total budget.")
    for _, place in candidates.iterrows():
        with st.container(border=True):
            st.subheader(f"{place['Destination']} · {place['Category']}")
            st.write(f"Popularity score in our sample dataset: {place['Popularity']}/10")
            c1, c2, c3 = st.columns(3)
            c1.metric("Hotel estimate", f"LKR {place['Estimated_Hotel_Total']:,.0f}")
            c2.metric("Activities + local transport", f"LKR {place['Estimated_Activities_Transport']:,.0f}")
            c3.metric("Estimated total", f"LKR {place['Estimated_Trip_Total']:,.0f}")
            if place["Within_Budget"]:
                st.success("Within the entered budget (sample estimate).")
            else:
                st.warning("Above the entered budget (sample estimate).")
            st.write(f"**Accommodation example:** {place['Hotel']} — LKR {place['Hotel_Nightly_Rate']:,} per night per sample room.")
            st.caption(place["Hotel_Note"] + f" Planning assumption: {rooms_needed} room(s) for {travellers} traveller(s).")
            st.write("**Places to explore:** " + " · ".join(place["Attractions"]))

    # Choose the first affordable recommendation; if none, use the top candidate for a transparent example plan.
    selected = affordable.iloc[0] if not affordable.empty else candidates.iloc[0]
    destination = selected["Destination"]
    st.header(f"3. Your suggested {trip_days}-day plan: {destination}")
    st.write(f"Starting from **{start_location}**. Confirm transport time and fares before departure.")

    attractions = selected["Attractions"]
    for day_index in range(trip_days):
        current_day = start_date + timedelta(days=day_index)
        with st.expander(f"Day {day_index + 1} · {current_day.strftime('%A, %d %B %Y')}", expanded=(day_index == 0)):
            st.write(f"**Morning:** Visit {attractions[(day_index * 2) % len(attractions)]}.")
            st.write(f"**Afternoon:** Explore {attractions[(day_index * 2 + 1) % len(attractions)]}.")
            st.write("**Evening:** Dinner and rest at your accommodation.")
            st.caption("Activity order is a suggested outline. Check local opening times, travel distances and conditions.")

    st.header("4. Weather around your travel dates")
    daily, weather_error = get_weather(destination, start_date, end_date)
    if daily:
        weather_df = pd.DataFrame({
            "Date": daily.get("time", []),
            "Max temp (°C)": daily.get("temperature_2m_max", []),
            "Min temp (°C)": daily.get("temperature_2m_min", []),
            "Rain chance (%)": daily.get("precipitation_probability_max", []),
            "Conditions": [weather_description(x) for x in daily.get("weather_code", [])],
        })
        st.dataframe(weather_df, use_container_width=True, hide_index=True)
        st.caption("Forecast supplied by Open-Meteo. Forecast availability and accuracy vary by date.")
    else:
        st.warning(weather_error)

    st.header("5. Budget summary")
    st.write(f"**Selected destination:** {destination}")
    st.write(f"**Estimated total:** LKR {selected['Estimated_Trip_Total']:,.0f}")
    st.write(f"**Remaining budget:** LKR {total_budget - selected['Estimated_Trip_Total']:,.0f}")
    st.caption("This is an educational prototype. It does not yet search live hotel inventory, make reservations, or verify transport fares.")

st.divider()
st.caption("TripMate AI · A student project for Sri Lankan travel planning")
