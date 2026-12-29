import math
from datetime import date, timedelta
import streamlit as st

st.set_page_config(page_title="TripMate AI", page_icon="🧭", layout="wide")

# Planning dataset: destination names and categories.
# Accommodation and attraction prices below are DEMO estimates, not live hotel quotes.
DESTINATIONS = [
    ("Ella", "Nature", 6.9, 81.05, 1.00),
    ("Nuwara Eliya", "Nature", 6.97, 80.77, 1.10),
    ("Haputale", "Nature", 6.77, 80.96, 0.95),
    ("Bandarawela", "Nature", 6.83, 80.99, 0.90),
    ("Badulla", "Nature", 6.99, 81.05, 0.85),
    ("Ohiya", "Nature", 6.82, 80.84, 0.90),
    ("Belihuloya", "Nature", 6.72, 80.79, 0.80),
    ("Horton Plains", "Nature", 6.80, 80.80, 1.00),
    ("Knuckles", "Nature", 7.45, 80.85, 1.00),
    ("Sinharaja", "Nature", 6.42, 80.50, 0.85),
    ("Kitulgala", "Adventure", 6.99, 80.42, 0.85),
    ("Riverston", "Adventure", 7.52, 80.73, 0.90),
    ("Adam's Peak", "Adventure", 6.81, 80.50, 0.90),
    ("Kandy", "Culture", 7.29, 80.64, 1.00),
    ("Matale", "Culture", 7.47, 80.62, 0.85),
    ("Dambulla", "Culture", 7.86, 80.65, 0.90),
    ("Sigiriya", "History", 7.95, 80.75, 1.10),
    ("Polonnaruwa", "History", 7.94, 81.00, 0.95),
    ("Anuradhapura", "History", 8.31, 80.40, 0.90),
    ("Mihintale", "History", 8.35, 80.51, 0.80),
    ("Jaffna", "Culture", 9.66, 80.01, 0.90),
    ("Trincomalee", "Beach", 8.57, 81.23, 1.00),
    ("Nilaveli", "Beach", 8.69, 81.19, 1.00),
    ("Pasikudah", "Beach", 7.92, 81.57, 1.05),
    ("Arugam Bay", "Beach", 6.84, 81.84, 1.05),
    ("Batticaloa", "Culture", 7.73, 81.70, 0.85),
    ("Kalpitiya", "Beach", 8.23, 79.76, 0.95),
    ("Puttalam", "Nature", 8.04, 79.84, 0.80),
    ("Mannar", "Nature", 8.98, 79.90, 0.85),
    ("Wilpattu", "Nature", 8.47, 80.00, 1.00),
    ("Habarana", "Nature", 8.05, 80.75, 0.90),
    ("Yala", "Nature", 6.37, 81.52, 1.10),
    ("Udawalawe", "Nature", 6.44, 80.89, 0.95),
    ("Kataragama", "Culture", 6.42, 81.33, 0.85),
    ("Tissamaharama", "Nature", 6.28, 81.29, 0.85),
    ("Tangalle", "Beach", 6.02, 80.79, 0.95),
    ("Mirissa", "Beach", 5.95, 80.45, 1.10),
    ("Galle", "Culture", 6.03, 80.22, 1.05),
    ("Unawatuna", "Beach", 6.01, 80.25, 1.05),
    ("Hikkaduwa", "Beach", 6.14, 80.10, 1.00),
    ("Bentota", "Beach", 6.42, 79.99, 1.00),
]

ATTRACTIONS = {
    "Ella": ["Nine Arches Bridge", "Little Adam's Peak", "Ella town"],
    "Nuwara Eliya": ["Gregory Lake", "Victoria Park", "Tea country viewpoints"],
    "Kandy": ["Temple of the Tooth area", "Kandy Lake", "Peradeniya gardens"],
    "Galle": ["Galle Fort", "Lighthouse area", "Old town streets"],
    "Mirissa": ["Mirissa Beach", "Coconut Tree Hill", "Coastal viewpoints"],
    "Sigiriya": ["Sigiriya Rock area", "Pidurangala area", "Habarana village"],
    "Dambulla": ["Dambulla Cave Temple", "Ibbankatuwa area", "Local markets"],
    "Trincomalee": ["Fort Frederick", "Koneswaram area", "Town beach"],
    "Anuradhapura": ["Ancient city area", "Ruwanwelisaya area", "Abhayagiri area"],
    "Polonnaruwa": ["Ancient city ruins", "Parakrama Samudra", "Gal Vihara area"],
    "Jaffna": ["Jaffna Fort", "Nallur area", "Library area"],
    "Haputale": ["Lipton's Seat area", "Dambatenne Tea Factory area", "Town viewpoints"],
    "Kitulgala": ["Kelani River area", "Forest trails", "Waterfall viewpoints"],
    "Yala": ["Yala park area", "Kirinda Beach", "Tissamaharama lake"],
    "Udawalawe": ["Udawalawe reservoir", "Elephant Transit Home area", "Nature viewpoints"],
}
DEFAULT_ATTRACTIONS = ["Town centre walk", "Local viewpoint", "Nearby nature or cultural site"]

def get_attractions(place):
    return ATTRACTIONS.get(place, DEFAULT_ATTRACTIONS)

def hotel_options(place, factor):
    # Generic accommodation types, not real hotel names or confirmed availability.
    base = int(6500 * factor)
    return [
        {"name": "Budget guesthouse (sample)", "rate": base, "capacity": 2},
        {"name": "Family lodge (sample)", "rate": int(base * 1.45), "capacity": 4},
        {"name": "Comfort hotel (sample)", "rate": int(base * 2.0), "capacity": 4},
    ]

def money(value):
    return f"Rs. {value:,.0f}"

st.title("🧭 TripMate AI – Sri Lanka Trip Planner")
st.caption("Plan a trip, compare estimated costs and choose accommodation and transport.")

with st.sidebar:
    st.header("Your trip")
    origin = st.text_input("Starting location", "Ratnapura")
    start_date = st.date_input("Departure date", date.today() + timedelta(days=7))
    end_date = st.date_input("Return date", start_date + timedelta(days=1))
    travellers = st.number_input("Number of travellers", min_value=1, max_value=30, value=7, step=1)
    total_budget = st.number_input("Total budget for everyone (LKR)", min_value=1000, value=80000, step=5000)
    preference = st.selectbox("Travel preference", ["Any", "Beach", "Nature", "Culture", "History", "Adventure"])

st.subheader("1. Trip details")
days = max(1, (end_date - start_date).days + 1)
nights = max(1, (end_date - start_date).days)
if end_date < start_date:
    st.error("Return date must be on or after departure date.")
    st.stop()

st.info(f"{travellers} travellers · {days} days · {nights} night(s) · Total budget {money(total_budget)}")

st.subheader("2. Transport planning")
st.write("Enter the approximate one-way road distance from your starting location to the destination. TripMate AI doubles it for the return journey.")
distance_one_way = st.number_input("Approximate one-way distance (km)", min_value=1.0, max_value=1500.0, value=150.0, step=5.0)
round_trip_km = distance_one_way * 2

with st.expander("Edit transport planning rates (sample assumptions)", expanded=False):
    st.caption("These are editable planning assumptions, not live fares. Check current fares and route availability before travelling.")
    bus_rate = st.number_input("Bus estimate per person per km (LKR)", min_value=0.0, value=8.0, step=0.5)
    train_rate = st.number_input("Train estimate per person per km (LKR)", min_value=0.0, value=6.0, step=0.5)
    car_rate = st.number_input("Private car estimate per km (LKR)", min_value=0.0, value=100.0, step=5.0)
    van_rate = st.number_input("Van estimate per km (LKR)", min_value=0.0, value=130.0, step=5.0)

transport_costs = {
    "Public bus (estimated)": round(round_trip_km * bus_rate * travellers),
    "Train (estimated; only if route is served)": round(round_trip_km * train_rate * travellers),
    "Private car (estimated vehicle cost)": round(round_trip_km * car_rate),
    "Van (estimated vehicle cost)": round(round_trip_km * van_rate),
}
transport_choice = st.selectbox("Choose transport", list(transport_costs.keys()))
selected_transport_cost = transport_costs[transport_choice]
cols = st.columns(4)
for col, (name, cost) in zip(cols, transport_costs.items()):
    col.metric(name.replace(" (estimated)", ""), money(cost))
st.caption(f"Return distance used: {round_trip_km:,.0f} km. For bus/train, the estimate is per traveller; for car/van, it is per vehicle. Train routes and fares must be verified.")

st.subheader("3. Food and attraction estimates")
food_per_person_day = st.number_input("Food budget per person per day (LKR)", min_value=0, value=1800, step=100)
food_total = food_per_person_day * travellers * days
attraction_budget_per_person = st.number_input("Attraction/entry-fee allowance per person for the whole trip (LKR)", min_value=0, value=1000, step=100)
attraction_total = attraction_budget_per_person * travellers
extra_allowance = st.number_input("Extra/emergency allowance for the group (LKR)", min_value=0, value=5000, step=500)

st.subheader("4. Choose a destination")
filtered = [d for d in DESTINATIONS if preference == "Any" or d[1] == preference]
destination_names = [d[0] for d in filtered]
destination = st.selectbox("Destination", destination_names)
selected = next(d for d in DESTINATIONS if d[0] == destination)
place, category, lat, lon, factor = selected

st.subheader("5. Choose accommodation")
hotels = hotel_options(place, factor)
hotel_labels = []
hotel_details = {}
for h in hotels:
    rooms = math.ceil(travellers / h["capacity"])
    cost = h["rate"] * rooms * nights
    label = f'{h["name"]} — {money(h["rate"])} per room/night; {rooms} room(s); total {money(cost)}'
    hotel_labels.append(label)
    hotel_details[label] = (h, rooms, cost)
hotel_label = st.selectbox("Accommodation options (sample estimates)", hotel_labels)
hotel, rooms_needed, hotel_total = hotel_details[hotel_label]
st.caption("These are example accommodation categories and estimated rates, not actual named hotels, live prices or confirmed availability. Contact properties directly to confirm room capacity and prices.")

st.subheader("6. Your estimated trip budget")
grand_total = hotel_total + food_total + selected_transport_cost + attraction_total + extra_allowance
remaining = total_budget - grand_total
budget_cols = st.columns(2)
budget_cols[0].metric("Estimated total", money(grand_total))
budget_cols[1].metric("Budget remaining", money(remaining), delta=money(remaining))
breakdown = {
    "Accommodation": hotel_total,
    "Food": food_total,
    f"Transport – {transport_choice}": selected_transport_cost,
    "Attractions allowance": attraction_total,
    "Extra allowance": extra_allowance,
}
st.table([{"Expense": k, "Estimated group cost": money(v)} for k, v in breakdown.items()])

if remaining >= 0:
    st.success("This estimate is within your total budget.")
else:
    st.error(f"This plan is over budget by {money(abs(remaining))}. Try a cheaper accommodation, transport option or a lower daily food allowance.")

st.subheader("7. Places to visit")
for item in get_attractions(place):
    st.write("• " + item)
st.caption("Attraction suggestions are starting points. Check opening days, entry fees, weather and local conditions before travelling.")

st.subheader("8. Simple day-by-day plan")
for day in range(1, days + 1):
    with st.expander(f"Day {day}", expanded=(day == 1)):
        if day == 1:
            st.write(f"Travel from {origin} to {place}. Check in, have lunch, and visit one or two nearby attractions.")
        elif day == days:
            st.write(f"Breakfast, visit another nearby attraction if time allows, then return from {place} to {origin}.")
        else:
            st.write("Breakfast, visit nearby attractions, take meal breaks and return to your accommodation.")

st.subheader("9. Weather forecast")
st.caption("A forecast can only be requested for dates supported by the weather service. This feature needs an internet connection.")
if st.button("Check weather for selected destination"):
    try:
        import requests
        forecast_days = (end_date - date.today()).days
        if forecast_days < 0 or forecast_days > 15:
            st.warning("Weather forecasts are generally available only for the coming days. Try dates within the next 15 days.")
        else:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "timezone": "Asia/Colombo",
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
            }
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            weather = response.json().get("daily", {})
            if not weather.get("time"):
                st.warning("Weather information is not available for these dates.")
            else:
                for i, day_text in enumerate(weather["time"]):
                    st.write(
                        f"**{day_text}** — High {weather['temperature_2m_max'][i]}°C, "
                        f"Low {weather['temperature_2m_min'][i]}°C, "
                        f"Rain chance {weather['precipitation_probability_max'][i]}%"
                    )
    except Exception as error:
        st.warning(f"Could not load weather right now: {error}")

st.divider()
st.caption("TripMate AI is a student project. All cost figures are estimates for planning, not bookings or guaranteed prices. Confirm transport fares, accommodation, entry fees and weather before departure.")
