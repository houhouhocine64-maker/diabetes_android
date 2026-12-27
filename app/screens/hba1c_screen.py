from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
import datetime
from db import get_avg_glucose
from hba1c import calc_hba1c, hba1c_tag

class Hba1cScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        main = BoxLayout(orientation='vertical', padding=15, spacing=10)
        header = BoxLayout(size_hint_y=None, height=50)
        back = Button(text="←", size_hint_x=None, width=50)
        back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        header.add_widget(back)
        header.add_widget(Label(text="HbA1c estimée", font_size='20sp'))
        main.add_widget(header)
        btn = Button(text="🔄 Actualiser", size_hint_y=None, height=50, background_color=(0.2, 0.5, 0.85, 1))
        btn.bind(on_press=lambda x: self.refresh())
        main.add_widget(btn)
        self.scroll = ScrollView(size_hint=(1, 1))
        self.results = BoxLayout(orientation='vertical', spacing=8, size_hint_y=None, padding=10)
        self.results.bind(minimum_height=self.results.setter('height'))
        self.scroll.add_widget(self.results)
        main.add_widget(self.scroll)
        self.add_widget(main)

    def on_enter(self):
        self.refresh()

    def refresh(self):
        self.results.clear_widgets()
        ref = datetime.date.today()
        for label, days in [("1 jour", 1), ("7 jours", 7), ("30 jours", 30), ("90 jours", 90)]:
            avg, count = get_avg_glucose(days, ref)
            if avg is None:
                text = f"{label}: Aucune donnée"
                color = (0.6, 0.6, 0.6, 1)
            else:
                hb = calc_hba1c(avg)
                tag = hba1c_tag(hb)
                color = {"good": (0.15, 0.68, 0.38, 1), "ok": (0.9, 0.5, 0.13, 1), "bad": (0.9, 0.3, 0.24, 1)}.get(tag, (0.6, 0.6, 0.6, 1))
                text = f"{label}:  {hb:.2f}%  (moyenne {avg:.1f} mg/dL, {count} lectures)"
            self.results.add_widget(Label(text=text, color=color, font_size='16sp', size_hint_y=None, height=50))
