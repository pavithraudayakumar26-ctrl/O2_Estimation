import streamlit as st
import pandas as pd
import numpy as np
import folium
from streamlit_folium import st_folium
import matplotlib.pyplot as plt
from geopy.geocoders import Nominatim

st.set_page_config(page_title="Crop Oxygen Estimation System", layout="wide")

st.title("🌍 Location-Based Crop Oxygen Estimation System")

# =========================
# LOAD DATASET
# =========================

@st.cache_data
def load_data():
    df = pd.read_csv("crop_production.csv")
    df.columns = df.columns.str.strip().str.lower()
    return df

crop_df = load_data()

# =========================
# SIDEBAR INPUTS
# =========================

st.sidebar.header("Location & Crop Inputs")

location_name = st.sidebar.text_input("Enter Location (City/District)", "Vellore")

crop_type = st.sidebar.selectbox(
    "Select Crop Type",
    crop_df["crop"].unique()
)

growth_stage = st.sidebar.selectbox(
    "Growth Stage",
    ["Early", "Vegetative", "Flowering", "Maturity"]
)

ndvi = st.sidebar.slider("NDVI Value", 0.2, 0.9, 0.6)

temperature = st.sidebar.slider("Temperature (°C)", 15, 45, 30)

solar_radiation = st.sidebar.slider("Solar Radiation (MJ/m²)", 10, 30, 20)

field_area = st.sidebar.number_input("Field Area (Acres)", min_value=1, value=5)

# =========================
# GET LATITUDE & LONGITUDE
# =========================

geolocator = Nominatim(user_agent="oxygen_app")

try:
    location = geolocator.geocode(location_name)
    latitude = location.latitude
    longitude = location.longitude
except:
    latitude = 12.9165
    longitude = 79.1325
    st.warning("Location not found. Defaulting to Vellore.")

# =========================
# GET CROP DATA
# =========================

selected_crop = crop_df[crop_df["crop"] == crop_type]

biomass = float(selected_crop["avg_yield_tph"].mean())

efficiency = 0.75  # assumed efficiency factor

# =========================
# GROWTH STAGE FACTOR
# =========================

stage_factor = {
    "Early": 0.5,
    "Vegetative": 1.3,
    "Flowering": 1.0,
    "Maturity": 0.6
}

phenology_factor = stage_factor[growth_stage]

# =========================
# NDVI → LAI
# =========================

lai = 3.618 * ndvi - 0.118

# =========================
# AREA CONVERSION
# =========================

area_hectare = field_area * 0.404686

# =========================
# OXYGEN CALCULATION
# =========================

oxygen_yearly = biomass * 1.2 * area_hectare

environment_factor = (ndvi * efficiency) * (temperature / 30) * (solar_radiation / 20)

oxygen_daily = (oxygen_yearly / 365) * environment_factor * phenology_factor

# =========================
# DISPLAY RESULTS
# =========================

col1, col2 = st.columns(2)

with col1:
    st.metric("Latitude", round(latitude, 4))
    st.metric("Longitude", round(longitude, 4))
    st.metric("Leaf Area Index (LAI)", round(lai, 2))
    st.metric("Daily Oxygen (tons)", round(oxygen_daily, 3))

with col2:
    st.subheader("Monthly Oxygen Prediction")

    days = np.arange(1, 31)
    monthly_prediction = oxygen_daily * days

    plt.figure()
    plt.plot(days, monthly_prediction)
    plt.xlabel("Days")
    plt.ylabel("Oxygen (tons)")
    st.pyplot(plt)

# =========================
# DYNAMIC MAP
# =========================

st.subheader("Dynamic Field Location Map")

m = folium.Map(location=[latitude, longitude], zoom_start=10)

folium.Marker(
    location=[latitude, longitude],
    popup=f"{crop_type} - {growth_stage}",
    tooltip=location_name
).add_to(m)

st_folium(m, width=700, height=500)

st.write("Final Year Project - Location Adaptive Oxygen Estimation System")