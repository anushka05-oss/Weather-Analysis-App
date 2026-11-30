
import streamlit as st
import requests
import pandas as pd


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Weather Insights",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================
# 2. PREMIUM DARK THEME
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #080d1b;
    color: #f8fafc;
    font-family: 'Inter', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stToolbar"] {
    right: 2rem;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4, p, label {
    color: #f8fafc !important;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    letter-spacing: -1.5px;
    background: linear-gradient(90deg, #ffffff, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtitle {
    color: #94a3b8 !important;
    font-size: 14px;
    margin-top: -8px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 15px;
    color: #f1f5f9;
}

.hero-card {
    background: linear-gradient(120deg, #172554, #312e81, #4c1d95);
    border: 1px solid rgba(167, 139, 250, 0.25);
    border-radius: 24px;
    padding: 30px;
    margin-top: 20px;
    margin-bottom: 20px;
    box-shadow: 0 15px 40px rgba(0,0,0,0.25);
}

.hero-location {
    color: #c4b5fd !important;
    font-size: 15px;
    font-weight: 600;
}

.hero-temp {
    font-size: 64px;
    font-weight: 800;
    letter-spacing: -3px;
    color: #ffffff !important;
    line-height: 1.2;
}

.hero-condition {
    font-size: 19px;
    color: #ddd6fe !important;
    font-weight: 500;
}

.hero-icon {
    font-size: 75px;
    text-align: center;
}

.hero-detail {
    color: #ddd6fe !important;
    font-size: 13px;
    margin-top: 8px;
}

.weather-card {
    background: linear-gradient(145deg, #151e33, #101729);
    border: 1px solid #26334d;
    border-radius: 18px;
    padding: 19px;
    min-height: 115px;
    margin-bottom: 12px;
    box-shadow: 0 8px 22px rgba(0,0,0,0.12);
}

.card-label {
    color: #94a3b8 !important;
    font-size: 13px;
    font-weight: 500;
}

.card-value {
    color: #f8fafc !important;
    font-size: 25px;
    font-weight: 700;
    margin-top: 9px;
}

.card-icon {
    font-size: 21px;
}

.forecast-card {
    background: #151e33;
    border: 1px solid #26334d;
    border-radius: 15px;
    padding: 15px 8px;
    text-align: center;
    min-height: 135px;
}

.forecast-day {
    color: #94a3b8 !important;
    font-size: 12px;
}

.forecast-icon {
    font-size: 27px;
    margin: 8px 0;
}

.forecast-temp {
    color: #f8fafc !important;
    font-weight: 700;
    font-size: 15px;
}

.forecast-low {
    color: #94a3b8 !important;
    font-size: 12px;
}

div[data-testid="stTextInput"] input {
    background: #151e33;
    color: white;
    border: 1px solid #334155;
    border-radius: 12px;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #8b5cf6;
    box-shadow: 0 0 0 1px #8b5cf6;
}

div[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(90deg, #7c3aed, #6366f1);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: 700;
    min-height: 42px;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: linear-gradient(90deg, #6d28d9, #4f46e5);
    color: white;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #26334d;
    border-radius: 14px;
    overflow: hidden;
}

div[data-testid="stMetric"] {
    background: #151e33;
    border: 1px solid #26334d;
    border-radius: 15px;
    padding: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
}

div[data-testid="stMetricValue"] {
    color: #ffffff !important;
}

hr {
    border-color: #26334d;
}

.stCaption {
    color: #94a3b8 !important;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. WEATHER INFORMATION
# ==========================================

WEATHER_CODES = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing Rime Fog",
    51: "Light Drizzle",
    53: "Moderate Drizzle",
    55: "Dense Drizzle",
    61: "Slight Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    71: "Slight Snowfall",
    73: "Moderate Snowfall",
    75: "Heavy Snowfall",
    80: "Rain Showers",
    81: "Moderate Rain Showers",
    82: "Heavy Rain Showers",
    85: "Snow Showers",
    86: "Heavy Snow Showers",
    95: "Thunderstorm",
    96: "Thunderstorm with Hail",
    99: "Heavy Thunderstorm"
}


def get_weather_description(code):
    return WEATHER_CODES.get(int(code), "Unknown Weather")


def get_weather_icon(code):
    code = int(code)

    if code == 0:
        return "☀️"
    elif code in [1, 2]:
        return "🌤️"
    elif code == 3:
        return "☁️"
    elif code in [45, 48]:
        return "🌫️"
    elif code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
        return "🌧️"
    elif code in [71, 73, 75, 85, 86]:
        return "❄️"
    elif code in [95, 96, 99]:
        return "⛈️"

    return "🌦️"


def get_wind_direction(degrees):
    directions = [
        "N", "NNE", "NE", "ENE",
        "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW",
        "W", "WNW", "NW", "NNW"
    ]

    index = round(float(degrees) / 22.5) % 16
    return directions[index]


# ==========================================
# 4. CITY SEARCH
# ==========================================

def search_city(city):

    city_parts = [part.strip() for part in city.split(",")]
    city_query = city_parts[0].casefold()

    # Fixed location for Dhar, Madhya Pradesh
    if city_query == "dhar":

        return {
            "name": "Dhar",
            "latitude": 22.6013,
            "longitude": 75.3025,
            "admin1": "Madhya Pradesh",
            "country": "India",
            "country_code": "IN"
        }

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city_parts[0],
        "count": 20,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    locations = response.json().get("results", [])

    if not locations:
        raise ValueError("City not found.")

    candidates = [
        loc for loc in locations
        if loc.get("name", "").casefold() == city_query
    ]

    if not candidates:
        candidates = locations

    for part in city_parts[1:]:

        matches = [
            loc for loc in candidates
            if part.casefold() in [
                loc.get("admin1", "").casefold(),
                loc.get("country", "").casefold()
            ]
        ]

        if not matches:
            raise ValueError(f"Could not find {city}.")

        candidates = matches

    return candidates[0]


# ==========================================
# 5. FETCH WEATHER DATA
# ==========================================

def fetch_weather(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "is_day,"
            "precipitation,"
            "weather_code,"
            "cloud_cover,"
            "pressure_msl,"
            "wind_speed_10m,"
            "wind_direction_10m,"
            "wind_gusts_10m"
        ),

        "hourly": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation_probability,"
            "wind_speed_10m"
        ),

        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum,"
            "precipitation_probability_max,"
            "wind_speed_10m_max"
        ),

        "forecast_days": 7,
        "timezone": "auto"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# 6. REUSABLE UI CARDS
# ==========================================

def weather_metric(icon, label, value):

    st.markdown(f"""
    <div class="weather-card">
        <div class="card-label">
            <span class="card-icon">{icon}</span>
            &nbsp; {label}
        </div>
        <div class="card-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 7. HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🌙 Weather Insights</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your personal real-time weather companion</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# 8. SEARCH BAR
# ==========================================

with st.form("weather_search"):

    col1, col2 = st.columns([4, 1])

    with col1:
        city_name = st.text_input(
            "Search Location",
            placeholder="Enter city name (e.g. Dhar, Mumbai, Delhi)"
        )

    with col2:
        st.write("")
        search_button = st.form_submit_button(
            "🔍 Search",
            use_container_width=True
        )


# ==========================================
# 9. SEARCH ACTION
# ==========================================

if search_button:

    if not city_name.strip():

        st.error("Please enter a city name.")

    else:

        try:

            with st.spinner("Getting live weather information..."):

                location = search_city(city_name)

                weather = fetch_weather(
                    location["latitude"],
                    location["longitude"]
                )

                st.session_state["weather_result"] = {
                    "location": location,
                    "weather": weather
                }

                st.session_state.pop("weather_error", None)

        except requests.exceptions.RequestException:

            st.session_state.pop("weather_result", None)

            st.session_state["weather_error"] = (
                "Unable to connect to the weather service. "
                "Please try again."
            )

        except (ValueError, KeyError):

            st.session_state.pop("weather_result", None)

            st.session_state["weather_error"] = (
                "Weather data not found for this location."
            )


# ==========================================
# 10. ERROR MESSAGE
# ==========================================

if "weather_error" in st.session_state:
    st.error(st.session_state["weather_error"])


# ==========================================
# 11. WEATHER DASHBOARD
# ==========================================

if "weather_result" in st.session_state:

    result = st.session_state["weather_result"]

    location = result["location"]
    weather = result["weather"]

    current = weather["current"]

    location_name = location.get("name", "Unknown")
    state_name = location.get("admin1", "")
    country_name = location.get("country", "")

    location_text = ", ".join(
        part for part in [
            location_name,
            state_name,
            country_name
        ] if part
    )

    weather_code = current["weather_code"]

    description = get_weather_description(weather_code)
    icon = get_weather_icon(weather_code)

    # ======================================
    # HERO WEATHER CARD
    # ======================================

    st.markdown(f"""
    <div class="hero-card">
        <div class="hero-location">
            📍 {location_text}
        </div>
        <div style="display:flex; align-items:center;
                    justify-content:space-between; flex-wrap:wrap;">
            <div>
                <div class="hero-temp">
                    {current['temperature_2m']}°C
                </div>
                <div class="hero-condition">
                    {description}
                </div>
                <div class="hero-detail">
                    Feels like {current['apparent_temperature']}°C
                    &nbsp; | &nbsp;
                    Humidity {current['relative_humidity_2m']}%
                </div>
                <div class="hero-detail">
                    Local time: {current['time']}
                </div>
            </div>
            <div class="hero-icon">{icon}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ======================================
    # CURRENT WEATHER DETAILS
    # ======================================

    st.markdown(
        '<div class="section-title">✦ Weather Overview</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        weather_metric(
            "🌡️", "Temperature",
            f"{current['temperature_2m']} °C"
        )

    with c2:
        weather_metric(
            "💧", "Humidity",
            f"{current['relative_humidity_2m']}%"
        )

    with c3:
        weather_metric(
            "🤔", "Feels Like",
            f"{current['apparent_temperature']} °C"
        )

    c4, c5, c6 = st.columns(3)

    with c4:
        weather_metric(
            "💨", "Wind Speed",
            f"{current['wind_speed_10m']} km/h"
        )

    with c5:
        weather_metric(
            "🌧️", "Precipitation",
            f"{current['precipitation']} mm"
        )

    with c6:
        weather_metric(
            "☁️", "Cloud Cover",
            f"{current['cloud_cover']}%"
        )

    c7, c8, c9 = st.columns(3)

    with c7:
        weather_metric(
            "🌬️", "Wind Gusts",
            f"{current['wind_gusts_10m']} km/h"
        )

    with c8:
        weather_metric(
            "🧭", "Wind Direction",
            get_wind_direction(
                current["wind_direction_10m"]
            )
        )

    with c9:
        weather_metric(
            "🔵", "Air Pressure",
            f"{current['pressure_msl']} hPa"
        )

    st.divider()

    # ======================================
    # NEXT 24 HOURS
    # ======================================

    st.markdown(
        '<div class="section-title">⏰ Next 24 Hours</div>',
        unsafe_allow_html=True
    )

    hourly = weather["hourly"]

    hourly_df = pd.DataFrame({
        "Time": hourly["time"],
        "Temperature (°C)": hourly["temperature_2m"],
        "Humidity (%)": hourly["relative_humidity_2m"],
        "Rain Probability (%)": hourly["precipitation_probability"],
        "Wind Speed (km/h)": hourly["wind_speed_10m"]
    })

    hourly_df = hourly_df[
        hourly_df["Time"] >= current["time"]
    ].head(24)

    if not hourly_df.empty:

        chart_df = hourly_df.copy()

        chart_df["Time"] = pd.to_datetime(
            chart_df["Time"]
        )

        chart_df = chart_df.set_index("Time")

        st.markdown("**Temperature Trend**")

        st.line_chart(
            chart_df[["Temperature (°C)"]]
        )

        st.markdown("**Hourly Weather Details**")

        st.dataframe(
            hourly_df,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ======================================
    # 7 DAY FORECAST
    # ======================================

    st.markdown(
        '<div class="section-title">📅 7-Day Forecast</div>',
        unsafe_allow_html=True
    )

    daily = weather["daily"]

    daily_df = pd.DataFrame({

        "Date": daily["time"],

        "Weather": [
            get_weather_description(code)
            for code in daily["weather_code"]
        ],

        "Max Temperature (°C)": daily[
            "temperature_2m_max"
        ],

        "Min Temperature (°C)": daily[
            "temperature_2m_min"
        ],

        "Rain Probability (%)": daily[
            "precipitation_probability_max"
        ],

        "Rainfall (mm)": daily[
            "precipitation_sum"
        ],

        "Max Wind Speed (km/h)": daily[
            "wind_speed_10m_max"
        ]
    })

    # Forecast cards
    forecast_columns = st.columns(7)

    for index, row in daily_df.iterrows():

        with forecast_columns[index]:

            day = pd.to_datetime(row["Date"]).strftime("%a")
            day_date = pd.to_datetime(row["Date"]).strftime("%d %b")

            day_code = daily["weather_code"][index]
            day_icon = get_weather_icon(day_code)

            st.markdown(f"""
            <div class="forecast-card">
                <div class="forecast-day">{day}</div>
                <div class="forecast-day">{day_date}</div>
                <div class="forecast-icon">{day_icon}</div>
                <div class="forecast-temp">
                    {row['Max Temperature (°C)']}°
                </div>
                <div class="forecast-low">
                    {row['Min Temperature (°C)']}° min
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    st.markdown("**Detailed Forecast**")

    st.dataframe(
        daily_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ======================================
    # TEMPERATURE CHART
    # ======================================

    st.markdown(
        '<div class="section-title">📊 Temperature Analysis</div>',
        unsafe_allow_html=True
    )

    temperature_chart = daily_df.set_index("Date")[
        [
            "Max Temperature (°C)",
            "Min Temperature (°C)"
        ]
    ]

    st.bar_chart(temperature_chart)

    # ======================================
    # RAINFALL CHART
    # ======================================

    st.markdown(
        '<div class="section-title">🌧️ Rainfall Analysis</div>',
        unsafe_allow_html=True
    )

    rainfall_chart = daily_df.set_index("Date")[
        ["Rainfall (mm)"]
    ]

    st.bar_chart(rainfall_chart)

    # ======================================
    # FOOTER
    # ======================================

    st.divider()

    st.markdown("""
    <div style="text-align:center; padding:20px 0;">
        <div style="color:#a78bfa; font-weight:700;
                    font-size:17px;">
            🌙 Weather Insights Dashboard
        </div>
        <div style="color:#64748b; font-size:12px;
                    margin-top:8px;">
            Powered by Open-Meteo Weather API
        </div>
        <div style="color:#475569; font-size:11px;
                    margin-top:5px;">
            Weather data is model-based and may differ
            from local observations.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 12. WELCOME SCREEN
# ==========================================

else:

    if "weather_error" not in st.session_state:

        st.markdown("""
        <div class="hero-card" style="text-align:center;">
            <div style="font-size:65px;">🌌</div>
            <div style="font-size:25px; font-weight:800;
                        color:white; margin-top:10px;">
                Explore the Weather
            </div>
            <div style="color:#c4b5fd; font-size:14px;
                        margin-top:10px;">
                Search any city to discover its live weather
                and upcoming forecast.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(
            '<div class="section-title">✦ What You Can Explore</div>',
            unsafe_allow_html=True
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            weather_metric(
                "🌡️", "Live Weather",
                "Current Conditions"
            )

        with c2:
            weather_metric(
                "⏰", "Hourly Forecast",
                "Next 24 Hours"
            )

        with c3:
            weather_metric(
                "📅", "Weekly Forecast",
                "Next 7 Days"
            )
