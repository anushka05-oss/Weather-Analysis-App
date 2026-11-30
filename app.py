
import streamlit as st
import requests
import pandas as pd


# ==========================================
# 1. APP CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Weather Insights Dashboard",
    page_icon="🌦️",
    layout="wide"
)


# ==========================================
# 2. WEATHER CODES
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
# 3. CITY SEARCH
# ==========================================

def search_city(city):

    city_parts = [part.strip() for part in city.split(",")]
    city_query = city_parts[0].casefold()

    # Special fixed location for Dhar, Madhya Pradesh
    if city_query == "dhar":

        return {
            "name": "Dhar",
            "latitude": 22.6013,
            "longitude": 75.3025,
            "admin1": "Madhya Pradesh",
            "country": "India",
            "country_code": "IN"
        }

    # Normal city search for other cities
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

    # Prefer exact city name
    candidates = [
        loc for loc in locations
        if loc.get("name", "").casefold() == city_query
    ]

    if not candidates:
        candidates = locations

    # Filter by state or country if provided
    for part in city_parts[1:]:

        matches = [
            loc for loc in candidates
            if part.casefold() in [
                loc.get("admin1", "").casefold(),
                loc.get("country", "").casefold()
            ]
        ]

        if not matches:
            raise ValueError(
                f"Could not find {city}."
            )

        candidates = matches

    return candidates[0]


# ==========================================
# 4. FETCH WEATHER DATA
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
# 5. DASHBOARD DESIGN
# ==========================================

st.markdown("""
<style>

.main {
    background-color: #f5f7fb;
}

.title {
    font-size: 36px;
    font-weight: 800;
    color: #2563eb;
}

.subtitle {
    color: #64748b;
    font-size: 16px;
}

</style>
""", unsafe_allow_html=True)


st.markdown(
    '<div class="title">🌦️ Weather Insights Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Live weather, hourly updates and 7-day forecasts for cities worldwide.</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# 6. CITY INPUT
# ==========================================

with st.form("weather_search"):

    col1, col2 = st.columns([4, 1])

    with col1:
        city_name = st.text_input(
            "Enter City Name",
            placeholder="Example: Dhar, Indore, Mumbai, Delhi"
        )

    with col2:
        st.write("")
        st.write("")

        search_button = st.form_submit_button(
            "🔍 Search Weather",
            use_container_width=True
        )


# ==========================================
# 7. SEARCH AND FETCH WEATHER
# ==========================================

if search_button:

    if not city_name.strip():

        st.error("Please enter a city name.")

    else:

        try:

            with st.spinner("Fetching weather data..."):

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
                "Unable to connect to weather service. "
                "Please check your internet connection."
            )

        except (ValueError, KeyError):

            st.session_state.pop("weather_result", None)

            st.session_state["weather_error"] = (
                "Unable to find weather data for this city."
            )


# ==========================================
# 8. DISPLAY ERRORS
# ==========================================

if "weather_error" in st.session_state:
    st.error(st.session_state["weather_error"])


# ==========================================
# 9. DISPLAY WEATHER DASHBOARD
# ==========================================

if "weather_result" in st.session_state:

    result = st.session_state["weather_result"]

    location = result["location"]
    weather = result["weather"]

    current = weather["current"]

    st.divider()

    # Location name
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

    st.subheader("📍 " + location_text)

    st.caption(
        "Local weather time: " + current["time"]
    )

    # Current weather condition
    weather_code = current["weather_code"]

    description = get_weather_description(weather_code)
    icon = get_weather_icon(weather_code)

    st.markdown(
        f"## {icon} {description}"
    )

    # ======================================
    # CURRENT WEATHER METRICS
    # ======================================

    st.subheader("Current Weather")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "🌡️ Temperature",
        f"{current['temperature_2m']} °C"
    )

    c2.metric(
        "🤔 Feels Like",
        f"{current['apparent_temperature']} °C"
    )

    c3.metric(
        "💧 Humidity",
        f"{current['relative_humidity_2m']} %"
    )

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "💨 Wind Speed",
        f"{current['wind_speed_10m']} km/h"
    )

    c5.metric(
        "🌧️ Precipitation",
        f"{current['precipitation']} mm"
    )

    c6.metric(
        "☁️ Cloud Cover",
        f"{current['cloud_cover']} %"
    )

    c7, c8, c9 = st.columns(3)

    c7.metric(
        "🌬️ Wind Gusts",
        f"{current['wind_gusts_10m']} km/h"
    )

    c8.metric(
        "🧭 Wind Direction",
        get_wind_direction(
            current["wind_direction_10m"]
        )
    )

    c9.metric(
        "🔵 Pressure",
        f"{current['pressure_msl']} hPa"
    )

    st.divider()

    # ======================================
    # NEXT 24 HOURS
    # ======================================

    st.subheader("⏰ Next 24 Hours")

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

        st.line_chart(
            chart_df[["Temperature (°C)"]]
        )

        st.dataframe(
            hourly_df,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ======================================
    # 7 DAY FORECAST
    # ======================================

    st.subheader("📅 7-Day Weather Forecast")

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

    st.dataframe(
        daily_df,
        use_container_width=True,
        hide_index=True
    )

    # ======================================
    # TEMPERATURE CHART
    # ======================================

    st.subheader("📊 Temperature Forecast")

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

    st.subheader("🌧️ Rainfall Forecast")

    rainfall_chart = daily_df.set_index("Date")[
        ["Rainfall (mm)"]
    ]

    st.bar_chart(rainfall_chart)

    st.divider()

    # Data source
    st.caption(
        "Weather data provided by Open-Meteo. "
        "Weather information is model-based and may differ "
        "from local observations. "
        "Source: https://open-meteo.com/"
    )


# ==========================================
# 10. INITIAL SCREEN
# ==========================================

else:

    if "weather_error" not in st.session_state:

        st.info(
            "👆 Enter a city name above and click "
            "'Search Weather' to see its weather."
        )

        st.write("")

        st.markdown("### Available weather information")

        c1, c2, c3 = st.columns(3)

        c1.write("🌡️ Current Temperature")
        c2.write("💧 Humidity")
        c3.write("💨 Wind Speed")

        c4, c5, c6 = st.columns(3)

        c4.write("🌧️ Rainfall")
        c5.write("📊 Weather Charts")
        c6.write("📅 7-Day Forecast")
