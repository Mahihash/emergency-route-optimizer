import streamlit as st
import numpy as np
import folium
from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation
import openrouteservice

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="Emergency Route Optimizer", page_icon="🚑", layout="wide")

# ---------- CSS FIX FOR SCROLL / FLICKER ----------
st.markdown("""
    <style>
    .stApp { scroll-behavior: smooth; }
    iframe { pointer-events: auto !important; }
    </style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown("<h2 style='text-align:center;'>🚑 Emergency Vehicle Route Optimizer</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>Real routes • Congestion prediction • Smart visualization</p>", unsafe_allow_html=True)
st.divider()

# ---------- LOCATION DETECTION ----------
st.subheader("📍 Detect or Enter Your Location")

loc = streamlit_geolocation()
if loc:
    user_lat, user_lon = loc['latitude'], loc['longitude']
    st.success(f"✅ Current Location: {user_lat:.4f}, {user_lon:.4f}")
else:
    st.warning("⚠️ Using default Hyderabad location.")
    user_lat, user_lon = 17.3850, 78.4867

# ---------- SIDEBAR INPUT ----------
st.sidebar.header("⚙️ Input Parameters")

start_name = st.sidebar.text_input("Start Location", "Akberbagh, Hyderabad")
destination_name = st.sidebar.text_input("Destination", "Masab Tank, Hyderabad")

hour = st.sidebar.slider("Hour of the Day", 0, 23, 9)
traffic_density = st.sidebar.slider("Traffic Density (%)", 0, 100, 40)
avg_speed = st.sidebar.slider("Average Speed (km/h)", 0, 120, 45)

# ---------- SESSION STATE ----------
if "predicted_congestion" not in st.session_state:
    st.session_state.predicted_congestion = None

# ---------- PREDICTION LOGIC ----------
def predict_congestion(hour, density, speed):
    congestion_score = 0.4 * density + 0.3 * (24 - hour) + 0.3 * (100 - speed) / 2
    return round(np.clip(congestion_score / 100, 0, 1) * 100, 2)

# ---------- ROUTE FETCH ----------
def get_route(api_key, start_place, end_place):
    client = openrouteservice.Client(key=api_key)
    start_coords = client.pelias_search(text=start_place)['features'][0]['geometry']['coordinates']
    end_coords = client.pelias_search(text=end_place)['features'][0]['geometry']['coordinates']
    route = client.directions(
        coordinates=[start_coords, end_coords],
        profile='driving-car',
        format='geojson'
    )
    return route, start_coords, end_coords

# ---------- BUTTON ----------
if st.sidebar.button("🚦 Predict & Show Route"):
    st.session_state.predicted_congestion = predict_congestion(hour, traffic_density, avg_speed)

# ---------- OUTPUT ----------
if st.session_state.predicted_congestion is not None:
    congestion = st.session_state.predicted_congestion

    # Color-coded message
    if congestion < 35:
        color = "green"
        st.success(f"🟢 Low Congestion: {congestion}% — Safe to travel!")
    elif congestion < 70:
        color = "orange"
        st.warning(f"🟠 Moderate Congestion: {congestion}% — Plan your route carefully.")
    else:
        color = "red"
        st.error(f"🔴 High Congestion: {congestion}% — Expect heavy delays!")

    st.markdown("### 🗺️ Real Route Visualization")

    try:
        # ✅ Use your actual OpenRouteService API key
        API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6ImMyYWFlZWZhMDBhODRjMGJhZjRiYWNiOGExYWJiMzM1IiwiaCI6Im11cm11cjY0In0="

        route_data, start_coords, end_coords = get_route(API_KEY, start_name, destination_name)

        # Center map between start and destination
        center_lat = (start_coords[1] + end_coords[1]) / 2
        center_lon = (start_coords[0] + end_coords[0]) / 2
        m = folium.Map(location=[center_lat, center_lon], zoom_start=12)

        # Add route
        folium.GeoJson(
            route_data,
            name="route",
            style_function=lambda x: {"color": color, "weight": 5, "opacity": 0.9},
        ).add_to(m)

        # Add markers
        folium.Marker(
            [start_coords[1], start_coords[0]],
            popup=f"Start: {start_name}",
            icon=folium.Icon(color="blue", icon="play"),
        ).add_to(m)
        folium.Marker(
            [end_coords[1], end_coords[0]],
            popup=f"Destination: {destination_name}",
            icon=folium.Icon(color="red", icon="flag"),
        ).add_to(m)

        # ✅ Stable map: no flicker, no jump
        placeholder = st.empty()
        with placeholder.container():
            st_folium(
                m,
                width=900,
                height=550,
                returned_objects=[],
                key="route_map"
            )

    except Exception as e:
        st.error(f"❌ Route Error: {e}")

else:
    st.info("⬅️ Enter locations and click **Predict & Show Route** to visualize.")
