from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
import datetime
from db import insert_glucose, get_glucose_by_date

class GlucoseScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        main = BoxLayout(orientation='vertical', padding=15, spacing=10)
        header = BoxLayout(size_hint_y=None, height=50)
        back = Button(text="←", size_hint_x=None, width=50)
        back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        header.add_widget(back)
        header.add_widget(Label(text="Glycémie", font_size='20sp'))
        main.add_widget(header)
        form = GridLayout(cols=2, spacing=8, size_hint_y=None, height=220)
        form.add_widget(Label(text="Valeur (mg/dL):"))
        self.val_input = TextInput(text="", input_filter='float', font_size='20sp')
        form.add_widget(self.val_input)
        form.add_widget(Label(text="Notes:"))
        self.notes_input = TextInput(text="")
        form.add_widget(self.notes_input)
        main.add_widget(form)
        btn = Button(text="✅ Enregistrer", size_hint_y=None, height=55, font_size='18sp', background_color=(0.15, 0.68, 0.38, 1))
        btn.bind(on_press=self.save_glucose)
        main.add_widget(btn)
        self.history = ScrollView(size_hint=(1, 1))
        self.history_layout = BoxLayout(orientation='vertical', spacing=4, size_hint_y=None)
        self.history_layout.bind(minimum_height=self.history_layout.setter('height'))
        self.history.add_widget(self.history_layout)
        main.add_widget(Label(text="Lectures du jour", size_hint_y=None, height=30))
        main.add_widget(self.history)
        self.add_widget(main)

    def on_enter(self):
        self.refresh_history()

    def refresh_history(self):
        self.history_layout.clear_widgets()
        today = datetime.date.today().strftime("%Y-%m-%d")
        rows = get_glucose_by_date(today)
        if not rows:
            self.history_layout.add_widget(Label(text="Aucune lecture", size_hint_y=None, height=40))
            return
        for ts, val, notes in rows:
            self.history_layout.add_widget(Label(text=f"{ts[11:16]}  {val:.0f} mg/dL  {notes or ''}",
                                                  size_hint_y=None, height=40))

    def save_glucose(self, instance):
        try:
            val = float(self.val_input.text.replace(',', '.'))
            if val <= 0 or val > 700: raise ValueError
        except ValueError:
            self.popup("Erreur", "Valeur invalide")
            return
        ts = datetime.datetime.now().isoformat()
        insert_glucose(ts, val, self.notes_input.text.strip())
        self.val_input.text = ""; self.notes_input.text = ""
        self.refresh_history()
        self.popup("OK", f"Sauvegardé: {val} mg/dL")

    def popup(self, title, msg):
        pop = Popup(title=title, content=Label(text=msg), size_hint=(0.8, 0.3))
        pop.open()
