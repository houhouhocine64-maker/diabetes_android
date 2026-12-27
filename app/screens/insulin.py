from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
import datetime
from db import insert_insulin, get_insulin_by_date

INSULIN_TYPES = {"apidra": "Apidra (SoloStar)", "lantus": "Lantus"}

class InsulinScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        main = BoxLayout(orientation='vertical', padding=15, spacing=10)
        header = BoxLayout(size_hint_y=None, height=50)
        back = Button(text="←", size_hint_x=None, width=50)
        back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        header.add_widget(back)
        header.add_widget(Label(text="Insuline", font_size='20sp'))
        main.add_widget(header)
        form = GridLayout(cols=2, spacing=8, size_hint_y=None, height=220)
        form.add_widget(Label(text="Type:"))
        self.type_btn = Button(text=INSULIN_TYPES["apidra"])
        self.type_btn.bind(on_press=self.toggle_type)
        form.add_widget(self.type_btn)
        form.add_widget(Label(text="Unités:"))
        self.units_input = TextInput(text="", input_filter='float', font_size='20sp')
        form.add_widget(self.units_input)
        form.add_widget(Label(text="Notes:"))
        self.notes_input = TextInput(text="")
        form.add_widget(self.notes_input)
        self.current_type = "apidra"
        main.add_widget(form)
        btn = Button(text="✅ Enregistrer", size_hint_y=None, height=55, font_size='18sp', background_color=(0.15, 0.68, 0.38, 1))
        btn.bind(on_press=self.save_insulin)
        main.add_widget(btn)
        self.history = ScrollView(size_hint=(1, 1))
        self.history_layout = BoxLayout(orientation='vertical', spacing=4, size_hint_y=None)
        self.history_layout.bind(minimum_height=self.history_layout.setter('height'))
        self.history.add_widget(self.history_layout)
        main.add_widget(Label(text="Doses du jour", size_hint_y=None, height=30))
        main.add_widget(self.history)
        self.add_widget(main)

    def toggle_type(self, instance):
        self.current_type = "lantus" if self.current_type == "apidra" else "apidra"
        self.type_btn.text = INSULIN_TYPES[self.current_type]

    def on_enter(self):
        self.refresh_history()

    def refresh_history(self):
        self.history_layout.clear_widgets()
        today = datetime.date.today().strftime("%Y-%m-%d")
        rows = get_insulin_by_date(today)
        if not rows:
            self.history_layout.add_widget(Label(text="Aucune dose", size_hint_y=None, height=40))
            return
        for ts, itype, units, notes in rows:
            self.history_layout.add_widget(Label(text=f"{ts[11:16]}  {INSULIN_TYPES.get(itype, itype)}  {units:g} U",
                                                  size_hint_y=None, height=40))

    def save_insulin(self, instance):
        try:
            units = float(self.units_input.text.replace(',', '.'))
            if units <= 0: raise ValueError
        except ValueError:
            self.popup("Erreur", "Unités invalides"); return
        ts = datetime.datetime.now().isoformat()
        insert_insulin(ts, self.current_type, units, self.notes_input.text.strip())
        self.units_input.text = ""; self.notes_input.text = ""
        self.refresh_history()
        self.popup("OK", f"Sauvegardé: {units:g} U")

    def popup(self, title, msg):
        pop = Popup(title=title, content=Label(text=msg), size_hint=(0.8, 0.3))
        pop.open()
