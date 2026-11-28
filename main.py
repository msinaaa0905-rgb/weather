import json
import threading
import urllib.request
import urllib.parse
from datetime import datetime
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy_garden.mapview import MapView, MapMarker

THEMES = {
    "Starlight": ["#080D1B", "#111A2D", "#F1F5FF", "#83B7FF"],
    "Dark": ["#111111", "#252525", "#FFFFFF", "#55B8FF"],
    "Light": ["#F1F5FA", "#FFFFFF", "#172033", "#2678D8"],
    "Cream": ["#F2EBDD", "#FFF8EA", "#40372C", "#A87943"],
}
WEATHER = {
    0: ("آسمان صاف", "☀"), 1: ("عمدتاً صاف", "🌤"), 2: ("نیمه ابری", "⛅"),
    3: ("ابری", "☁"), 45: ("مه", "🌫"), 48: ("مه یخ‌زده", "🌫"),
    51: ("نم‌نم باران", "🌦"), 53: ("باران ملایم", "🌦"), 55: ("باران شدید", "🌧"),
    61: ("باران خفیف", "🌧"), 63: ("باران", "🌧"), 65: ("باران شدید", "🌧"),
    71: ("برف خفیف", "🌨"), 73: ("برف", "❄"), 75: ("برف شدید", "❄"),
    80: ("رگبار باران", "🌦"), 81: ("رگبار باران", "🌧"), 82: ("رگبار شدید", "⛈"),
    85: ("رگبار برف", "🌨"), 86: ("برف شدید", "❄"), 95: ("رعد و برق", "⛈"),
    96: ("رعد و برق و تگرگ", "⛈"), 99: ("طوفان و تگرگ", "⛈")
}

def get_json(url, data=None, headers=None, timeout=30):
    req = urllib.request.Request(url, data=data, headers=headers or {"User-Agent": "SINA-AI-Weather/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.loads(res.read().decode("utf-8"))

def get_weather(city):
    q = urllib.parse.quote(city)
    geo = get_json("https://geocoding-api.open-meteo.com/v1/search?name=" + q + "&count=1&language=fa&format=json")
    if not geo.get("results"):
        raise ValueError("شهر پیدا نشد.")
    p = geo["results"][0]
    url = ("https://api.open-meteo.com/v1/forecast?latitude=" + str(p["latitude"]) +
           "&longitude=" + str(p["longitude"]) +
           "&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m"
           "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max"
           "&timezone=auto&forecast_days=5")
    return {"place": p, "data": get_json(url)}

KV = """
<Root>:
    orientation: "vertical"
    padding: "12dp"
    spacing: "8dp"
    canvas.before:
        Color:
            rgba: app.bg
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        size_hint_y: None
        height: "46dp"
        Label:
            text: "SINA.AI WEATHER"
            bold: True
            font_size: "21sp"
            color: app.fg
        Spinner:
            id: theme
            text: "Starlight"
            values: ["Starlight", "Dark", "Light", "Cream"]
            size_hint_x: .42
            on_text: app.set_theme(self.text)
    BoxLayout:
        size_hint_y: None
        height: "48dp"
        TextInput:
            id: city
            hint_text: "نام شهر را وارد کن"
            multiline: False
            halign: "right"
            on_text_validate: app.search_city()
        Button:
            text: "جستجو"
            size_hint_x: .30
            on_release: app.search_city()
    ScrollView:
        do_scroll_x: False
        BoxLayout:
            orientation: "vertical"
            size_hint_y: None
            height: self.minimum_height
            spacing: "8dp"
            Label:
                id: status
                text: "برای مشاهده آب‌وهوا، نام شهر را جستجو کن."
                color: app.fg
                size_hint_y: None
                height: "35dp"
            Label:
                id: current
                text: "☀  --°"
                font_size: "30sp"
                bold: True
                color: app.fg
                size_hint_y: None
                height: "75dp"
            Label:
                id: details
                text: "رطوبت: -- | باد: -- | دمای احساسی: --"
                color: app.fg
                size_hint_y: None
                height: "40dp"
            Label:
                text: "پیش‌بینی پنج روز آینده"
                bold: True
                color: app.accent
                size_hint_y: None
                height: "35dp"
            GridLayout:
                id: forecast
                cols: 1
                size_hint_y: None
                height: self.minimum_height
                row_default_height: "42dp"
                row_force_default: True
                spacing: "3dp"
            Label:
                text: "نقشه تعاملی"
                color: app.accent
                bold: True
                size_hint_y: None
                height: "32dp"
            MapView:
                id: map
                lat: 35.6892
                lon: 51.3890
                zoom: 5
                size_hint_y: None
                height: "220dp"
            Label:
                text: "گفت‌وگو با SINA.AI"
                color: app.accent
                bold: True
                size_hint_y: None
                height: "32dp"
            TextInput:
                id: api
                hint_text: "کلید API (در این نسخه فقط روی همین دستگاه وارد کن)"
                password: True
                multiline: False
                size_hint_y: None
                height: "46dp"
            TextInput:
                id: question
                hint_text: "سؤالت را درباره هوا یا هر موضوعی بنویس"
                multiline: False
                size_hint_y: None
                height: "46dp"
            Button:
                text: "ارسال به هوش مصنوعی"
                size_hint_y: None
                height: "44dp"
                on_release: app.ask_ai()
            Label:
                id: answer
                text: ""
                color: app.fg
                size_hint_y: None
                height: max(self.texture_size[1] + 20, 45)
                text_size: self.width - 20, None
"""

class Root(BoxLayout):
    pass

class SinaWeather(App):
    bg = (0.03, 0.05, 0.10, 1)
    fg = (0.94, 0.96, 1, 1)
    accent = (0.51, 0.72, 1, 1)

    def build(self):
        Builder.load_string(KV)
        self.root = Root()
        self.weather_result = None
        self.set_theme("Starlight")
        return self.root

    def set_theme(self, name):
        colors = THEMES.get(name, THEMES["Starlight"])
        def rgb(h):
            h = h.lstrip("#")
            return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4)) + (1,)
        self.bg, self.panel, self.fg, self.accent = map(rgb, colors)
        if self.root:
            self.root.canvas.ask_update()

    def search_city(self):
        city = self.root.ids.city.text.strip()
        if not city:
            self.root.ids.status.text = "ابتدا نام شهر را وارد کن."
            return
        self.root.ids.status.text = "در حال دریافت اطلاعات..."
        threading.Thread(target=self._weather_worker, args=(city,), daemon=True).start()

    def _weather_worker(self, city):
        try:
            result = get_weather(city)
            Clock.schedule_once(lambda dt: self.show_weather(result))
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self.root.ids.status, "text", "خطا: " + str(e)))

    def show_weather(self, result):
        self.weather_result = result
        p, w = result["place"], result["data"]
        c, d = w["current"], w["daily"]
        desc, icon = WEATHER.get(c["weather_code"], ("وضعیت نامشخص", "🌤"))
        self.root.ids.status.text = p.get("name", "") + " | " + p.get("country", "")
        self.root.ids.current.text = icon + "  " + str(round(c["temperature_2m"])) + "°  " + desc
        self.root.ids.details.text = ("رطوبت: " + str(c["relative_humidity_2m"]) + "%   |   باد: " +
            str(c["wind_speed_10m"]) + " km/h   |   دمای احساسی: " + str(round(c["apparent_temperature"])) + "°")
        box = self.root.ids.forecast
        box.clear_widgets()
        for i in range(5):
            day, ico = WEATHER.get(d["weather_code"][i], ("نامشخص", "🌤"))
            line = "{}  {}  {}° / {}°   بارش: {}%".format(d["time"][i], ico,
                round(d["temperature_2m_max"][i]), round(d["temperature_2m_min"][i]),
                d["precipitation_probability_max"][i])
            box.add_widget(Label(text=line, color=self.fg, size_hint_y=None, height="42dp"))
        self.root.ids.map.center_on(p["latitude"], p["longitude"])
        self.root.ids.map.zoom = 9
        self.root.ids.map.add_marker(MapMarker(lat=p["latitude"], lon=p["longitude"]))

    def ask_ai(self):
        key = self.root.ids.api.text.strip()
        question = self.root.ids.question.text.strip()
        if not key or not question:
            self.root.ids.answer.text = "کلید API و سؤال را وارد کن."
            return
        self.root.ids.answer.text = "در حال دریافت پاسخ..."
        threading.Thread(target=self._ai_worker, args=(key, question), daemon=True).start()

    def _ai_worker(self, key, question):
        try:
            context = "تو دستیار فارسی SINA.AI هستی. پاسخ دقیق و دوستانه بده."
            if self.weather_result:
                c = self.weather_result["data"]["current"]
                context += "\nآب‌وهوای شهر {}: دما {} درجه، رطوبت {} درصد، باد {} کیلومتر بر ساعت.".format(
                    self.weather_result["place"].get("name", ""), c["temperature_2m"],
                    c["relative_humidity_2m"], c["wind_speed_10m"])
            payload = json.dumps({"model":"gpt-4.1-mini","messages":[
                {"role":"system","content":context},{"role":"user","content":question}],
                "temperature":0.7,"max_tokens":500}).encode("utf-8")
            result = get_json("https://api.openai.com/v1/chat/completions", payload,
                {"Content-Type":"application/json","Authorization":"Bearer "+key}, 60)
            answer = result["choices"][0]["message"]["content"]
            Clock.schedule_once(lambda dt: setattr(self.root.ids.answer, "text", answer))
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self.root.ids.answer, "text", "خطا: " + str(e)))

if __name__ == "__main__":
    SinaWeather().run()
