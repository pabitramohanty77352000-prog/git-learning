import tkinter as tk
from tkinter import messagebox
from urllib.request import urlopen
from urllib.parse import quote
import json
from datetime import datetime


# =========================
# API FUNCTIONS
# =========================

def get_json(url):
    with urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def search_city(city):
    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={quote(city)}"
        "&count=1"
        "&language=en"
        "&format=json"
    )

    data = get_json(url)

    if "results" not in data or not data["results"]:
        raise ValueError("City not found.")

    return data["results"][0]


def get_weather(latitude, longitude, timezone):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}"
        f"&longitude={longitude}"
        "&current="
        "temperature_2m,"
        "relative_humidity_2m,"
        "apparent_temperature,"
        "precipitation,"
        "weather_code,"
        "wind_speed_10m,"
        "wind_direction_10m,"
        "surface_pressure,"
        "visibility,"
        "uv_index"
        f"&hourly="
        "temperature_2m,"
        "weather_code,"
        "precipitation_probability,"
        "relative_humidity_2m"
        "&daily="
        "weather_code,"
        "temperature_2m_max,"
        "temperature_2m_min,"
        "precipitation_probability_max,"
        "sunrise,"
        "sunset"
        "&forecast_days=7"
        f"&timezone={quote(timezone)}"
    )

    return get_json(url)


def get_air_quality(latitude, longitude, timezone):
    url = (
        "https://air-quality-api.open-meteo.com/v1/air-quality"
        f"?latitude={latitude}"
        f"&longitude={longitude}"
        "&hourly=european_aqi,pm2_5,pm10"
        "&forecast_days=5"
        f"&timezone={quote(timezone)}"
    )

    return get_json(url)


# =========================
# WEATHER DESCRIPTION
# =========================

def weather_info(code):
    weather = {
        0: ("☀", "Clear sky"),
        1: ("🌤", "Mainly clear"),
        2: ("⛅", "Partly cloudy"),
        3: ("☁", "Overcast"),
        45: ("🌫", "Fog"),
        48: ("🌫", "Depositing rime fog"),
        51: ("🌦", "Light drizzle"),
        53: ("🌦", "Moderate drizzle"),
        55: ("🌧", "Dense drizzle"),
        61: ("🌧", "Slight rain"),
        63: ("🌧", "Moderate rain"),
        65: ("🌧", "Heavy rain"),
        71: ("🌨", "Slight snow"),
        73: ("🌨", "Moderate snow"),
        75: ("❄", "Heavy snow"),
        80: ("🌦", "Rain showers"),
        81: ("🌧", "Moderate showers"),
        82: ("⛈", "Heavy showers"),
        95: ("⛈", "Thunderstorm"),
        96: ("⛈", "Thunderstorm with hail"),
        99: ("⛈", "Heavy thunderstorm"),
    }

    return weather.get(code, ("🌡", "Unknown"))


def wind_direction(degrees):
    directions = [
        "N", "NE", "E", "SE",
        "S", "SW", "W", "NW"
    ]

    index = round(degrees / 45) % 8
    return directions[index]


def air_quality_text(aqi):
    if aqi <= 20:
        return "Good"
    elif aqi <= 40:
        return "Fair"
    elif aqi <= 60:
        return "Moderate"
    elif aqi <= 80:
        return "Poor"
    elif aqi <= 100:
        return "Very Poor"
    else:
        return "Extremely Poor"


# =========================
# MAIN APPLICATION
# =========================

class WeatherApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Weather API")
        self.root.geometry("900x750")
        self.root.minsize(700, 650)

        self.bg = "#4285E8"
        self.card = "#5A92E8"
        self.card_dark = "#3478D8"
        self.white = "#FFFFFF"
        self.light = "#DDEBFF"

        self.root.configure(bg=self.bg)

        # Header
        header = tk.Frame(
            root,
            bg=self.bg
        )
        header.pack(fill="x", padx=30, pady=(25, 10))

        self.city_label = tk.Label(
            header,
            text="Dhenkanal",
            font=("Segoe UI", 28),
            fg=self.white,
            bg=self.bg
        )
        self.city_label.pack(side="left")

        self.search_entry = tk.Entry(
            header,
            font=("Segoe UI", 14),
            bg="white",
            fg="#222222",
            relief="flat"
        )
        self.search_entry.insert(0, "Dhenkanal")
        self.search_entry.pack(
            side="right",
            padx=(10, 5),
            ipady=8
        )

        search_button = tk.Button(
            header,
            text="Search",
            command=self.search_weather,
            font=("Segoe UI", 12, "bold"),
            bg="#FFFFFF",
            fg="#2868C7",
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2"
        )
        search_button.pack(side="right")

        # Main scroll area
        self.canvas = tk.Canvas(
            root,
            bg=self.bg,
            highlightthickness=0
        )
        self.canvas.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(25, 0)
        )

        scrollbar = tk.Scrollbar(
            root,
            orient="vertical",
            command=self.canvas.yview
        )
        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.content = tk.Frame(
            self.canvas,
            bg=self.bg
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.content,
            anchor="nw"
        )

        self.content.bind(
            "<Configure>",
            lambda event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.bind(
            "<Configure>",
            self.resize_canvas
        )

        self.create_widgets()

        self.root.bind(
            "<Return>",
            lambda event: self.search_weather()
        )

        # Load Dhenkanal automatically
        self.search_weather()


    def resize_canvas(self, event):
        self.canvas.itemconfig(
            self.canvas_window,
            width=event.width
        )


    def create_widgets(self):

        # =========================
        # CURRENT WEATHER
        # =========================

        self.current_card = tk.Frame(
            self.content,
            bg=self.card,
            padx=25,
            pady=25
        )
        self.current_card.pack(
            fill="x",
            padx=10,
            pady=10
        )

        self.weather_icon = tk.Label(
            self.current_card,
            text="☀",
            font=("Segoe UI Emoji", 55),
            bg=self.card,
            fg=self.white
        )
        self.weather_icon.pack()

        self.temperature = tk.Label(
            self.current_card,
            text="--°",
            font=("Segoe UI", 70, "bold"),
            bg=self.card,
            fg=self.white
        )
        self.temperature.pack()

        self.condition = tk.Label(
            self.current_card,
            text="Loading...",
            font=("Segoe UI", 20),
            bg=self.card,
            fg=self.white
        )
        self.condition.pack()

        self.high_low = tk.Label(
            self.current_card,
            text="",
            font=("Segoe UI", 15),
            bg=self.card,
            fg=self.light
        )
        self.high_low.pack(pady=(5, 0))


        # =========================
        # HOURLY FORECAST
        # =========================

        tk.Label(
            self.content,
            text="Hourly Forecast",
            font=("Segoe UI", 22, "bold"),
            bg=self.bg,
            fg=self.white
        ).pack(
            anchor="w",
            padx=15,
            pady=(20, 10)
        )

        self.hourly_frame = tk.Frame(
            self.content,
            bg=self.bg
        )
        self.hourly_frame.pack(
            fill="x",
            padx=10
        )


        # =========================
        # DETAILS
        # =========================

        tk.Label(
            self.content,
            text="Weather Details",
            font=("Segoe UI", 22, "bold"),
            bg=self.bg,
            fg=self.white
        ).pack(
            anchor="w",
            padx=15,
            pady=(25, 10)
        )

        self.details_frame = tk.Frame(
            self.content,
            bg=self.bg
        )
        self.details_frame.pack(
            fill="x",
            padx=10
        )


        # =========================
        # SUNRISE / SUNSET
        # =========================

        self.sun_card = tk.Frame(
            self.content,
            bg=self.card,
            padx=20,
            pady=20
        )
        self.sun_card.pack(
            fill="x",
            padx=10,
            pady=15
        )

        self.sun_label = tk.Label(
            self.sun_card,
            text="🌅 Sunrise       --        🌇 Sunset       --",
            font=("Segoe UI", 17),
            bg=self.card,
            fg=self.white
        )
        self.sun_label.pack()


        # =========================
        # AIR QUALITY
        # =========================

        tk.Label(
            self.content,
            text="Air Quality",
            font=("Segoe UI", 22, "bold"),
            bg=self.bg,
            fg=self.white
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 10)
        )

        self.aqi_card = tk.Frame(
            self.content,
            bg=self.card,
            padx=20,
            pady=20
        )
        self.aqi_card.pack(
            fill="x",
            padx=10
        )

        self.aqi_label = tk.Label(
            self.aqi_card,
            text="AQI: --",
            font=("Segoe UI", 22, "bold"),
            bg=self.card,
            fg=self.white
        )
        self.aqi_label.pack()

        self.aqi_status = tk.Label(
            self.aqi_card,
            text="Loading...",
            font=("Segoe UI", 14),
            bg=self.card,
            fg=self.light
        )
        self.aqi_status.pack()


        # =========================
        # 7 DAY FORECAST
        # =========================

        tk.Label(
            self.content,
            text="7-Day Forecast",
            font=("Segoe UI", 22, "bold"),
            bg=self.bg,
            fg=self.white
        ).pack(
            anchor="w",
            padx=15,
            pady=(25, 10)
        )

        self.daily_frame = tk.Frame(
            self.content,
            bg=self.bg
        )
        self.daily_frame.pack(
            fill="x",
            padx=10,
            pady=(0, 30)
        )


        # =========================
        # API CREDIT
        # =========================

        tk.Label(
            self.content,
            text="Weather data: Open-Meteo",
            font=("Segoe UI", 10),
            bg=self.bg,
            fg=self.light
        ).pack(
            pady=(0, 25)
        )


    # =========================
    # SEARCH WEATHER
    # =========================

    def search_weather(self):

        city = self.search_entry.get().strip()

        if not city:
            messagebox.showwarning(
                "Weather",
                "Please enter a city name."
            )
            return

        try:

            self.condition.config(text="Loading...")
            self.root.update_idletasks()

            location = search_city(city)

            name = location["name"]
            latitude = location["latitude"]
            longitude = location["longitude"]
            timezone = location["timezone"]

            weather = get_weather(
                latitude,
                longitude,
                timezone
            )

            air = get_air_quality(
                latitude,
                longitude,
                timezone
            )

            self.update_weather(
                name,
                weather,
                air
            )

        except Exception as error:

            messagebox.showerror(
                "Weather Error",
                f"Could not get weather data.\n\n{error}"
            )


    # =========================
    # UPDATE UI
    # =========================

    def update_weather(
        self,
        city,
        weather,
        air
    ):

        self.city_label.config(
            text=city
        )

        current = weather["current"]
        daily = weather["daily"]

        temperature = current["temperature_2m"]
        apparent = current["apparent_temperature"]
        humidity = current["relative_humidity_2m"]
        wind = current["wind_speed_10m"]
        wind_deg = current["wind_direction_10m"]
        pressure = current["surface_pressure"]
        visibility = current["visibility"]
        uv = current["uv_index"]
        code = current["weather_code"]

        icon, description = weather_info(code)

        self.weather_icon.config(
            text=icon
        )

        self.temperature.config(
            text=f"{round(temperature)}°"
        )

        self.condition.config(
            text=description
        )

        self.high_low.config(
            text=(
                f"Feels like {round(apparent)}°   "
                f"•   {round(daily['temperature_2m_min'][0])}° / "
                f"{round(daily['temperature_2m_max'][0])}°"
            )
        )

        # Clear old widgets
        for widget in self.hourly_frame.winfo_children():
            widget.destroy()

        for widget in self.details_frame.winfo_children():
            widget.destroy()

        for widget in self.daily_frame.winfo_children():
            widget.destroy()


        # =========================
        # HOURLY
        # =========================

        hourly = weather["hourly"]

        now = datetime.now()
        current_hour = now.hour

        start = current_hour

        for i in range(start, min(start + 6, len(hourly["time"]))):

            hour_text = hourly["time"][i]

            try:
                hour = datetime.fromisoformat(
                    hour_text
                ).strftime("%I %p").lstrip("0")
            except:
                hour = hour_text[-5:]

            temp = hourly["temperature_2m"][i]
            hour_code = hourly["weather_code"][i]

            hour_icon, _ = weather_info(
                hour_code
            )

            card = tk.Frame(
                self.hourly_frame,
                bg=self.card,
                padx=12,
                pady=12
            )

            card.pack(
                side="left",
                expand=True,
                fill="both",
                padx=4
            )

            tk.Label(
                card,
                text=hour,
                font=("Segoe UI", 11, "bold"),
                bg=self.card,
                fg=self.white
            ).pack()

            tk.Label(
                card,
                text=hour_icon,
                font=("Segoe UI Emoji", 24),
                bg=self.card,
                fg=self.white
            ).pack(
                pady=5
            )

            tk.Label(
                card,
                text=f"{round(temp)}°",
                font=("Segoe UI", 16, "bold"),
                bg=self.card,
                fg=self.white
            ).pack()


        # =========================
        # DETAILS
        # =========================

        details = [
            ("💧", "Humidity", f"{humidity}%"),
            ("🌡", "Feels Like", f"{round(apparent)}°C"),
            ("💨", "Wind", f"{round(wind)} km/h"),
            ("🧭", "Wind Direction", wind_direction(wind_deg)),
            ("⏲", "Pressure", f"{round(pressure)} hPa"),
            ("👁", "Visibility", f"{round(visibility / 1000, 1)} km"),
            ("☀", "UV Index", f"{round(uv, 1)}"),
            (
                "🌧",
                "Rain Probability",
                f"{daily['precipitation_probability_max'][0]}%"
            )
        ]

        for index, detail in enumerate(details):

            icon_text, title, value = detail

            row = index // 4
            column = index % 4

            card = tk.Frame(
                self.details_frame,
                bg=self.card,
                padx=15,
                pady=15
            )

            card.grid(
                row=row,
                column=column,
                padx=5,
                pady=5,
                sticky="nsew"
            )

            self.details_frame.grid_columnconfigure(
                column,
                weight=1
            )

            tk.Label(
                card,
                text=icon_text,
                font=("Segoe UI Emoji", 20),
                bg=self.card,
                fg=self.white
            ).pack()

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 10),
                bg=self.card,
                fg=self.light
            ).pack()

            tk.Label(
                card,
                text=value,
                font=("Segoe UI", 15, "bold"),
                bg=self.card,
                fg=self.white
            ).pack(
                pady=(5, 0)
            )


        # =========================
        # SUN
        # =========================

        sunrise = daily["sunrise"][0]
        sunset = daily["sunset"][0]

        sunrise = datetime.fromisoformat(
            sunrise
        ).strftime("%I:%M %p").lstrip("0")

        sunset = datetime.fromisoformat(
            sunset
        ).strftime("%I:%M %p").lstrip("0")

        self.sun_label.config(
            text=(
                f"🌅 Sunrise   {sunrise}"
                f"        •        "
                f"🌇 Sunset   {sunset}"
            )
        )


        # =========================
        # AIR QUALITY
        # =========================

        air_hourly = air["hourly"]

        aqi_values = air_hourly.get(
            "european_aqi",
            []
        )

        if aqi_values:

            aqi = aqi_values[0]

            if aqi is None:
                aqi = 0

            self.aqi_label.config(
                text=f"Air Quality Index: {round(aqi)}"
            )

            self.aqi_status.config(
                text=air_quality_text(aqi)
            )


        # =========================
        # DAILY FORECAST
        # =========================

        for i in range(
            min(7, len(daily["time"]))
        ):

            date = datetime.fromisoformat(
                daily["time"][i]
            )

            day = date.strftime("%a")

            max_temp = daily[
                "temperature_2m_max"
            ][i]

            min_temp = daily[
                "temperature_2m_min"
            ][i]

            rain = daily[
                "precipitation_probability_max"
            ][i]

            day_code = daily[
                "weather_code"
            ][i]

            day_icon, day_description = weather_info(
                day_code
            )

            card = tk.Frame(
                self.daily_frame,
                bg=self.card,
                padx=15,
                pady=15
            )

            card.pack(
                fill="x",
                pady=4
            )

            tk.Label(
                card,
                text=day,
                font=("Segoe UI", 13, "bold"),
                bg=self.card,
                fg=self.white,
                width=5
            ).pack(
                side="left"
            )

            tk.Label(
                card,
                text=day_icon,
                font=("Segoe UI Emoji", 23),
                bg=self.card,
                fg=self.white,
                width=4
            ).pack(
                side="left"
            )

            tk.Label(
                card,
                text=day_description,
                font=("Segoe UI", 11),
                bg=self.card,
                fg=self.light,
                anchor="w"
            ).pack(
                side="left",
                fill="x",
                expand=True
            )

            tk.Label(
                card,
                text=f"{round(min_temp)}° / {round(max_temp)}°",
                font=("Segoe UI", 13, "bold"),
                bg=self.card,
                fg=self.white
            ).pack(
                side="right"
            )

            tk.Label(
                card,
                text=f"💧 {rain}%",
                font=("Segoe UI", 10),
                bg=self.card,
                fg=self.light
            ).pack(
                side="right",
                padx=20
            )


# =========================
# START APPLICATION
# =========================

if __name__ == "__main__":

    root = tk.Tk()

    app = WeatherApp(root)

    root.mainloop()