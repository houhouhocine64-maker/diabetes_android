from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
import datetime
from report_gen import generate_report_html

class ReportScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        main = BoxLayout(orientation='vertical', padding=15, spacing=15)
        header = BoxLayout(size_hint_y=None, height=50)
        back = Button(text="←", size_hint_x=None, width=50)
        back.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        header.add_widget(back)
        header.add_widget(Label(text="Rapport", font_size='20sp'))
        main.add_widget(header)
        btn = Button(text="📄 Générer le rapport d'aujourd'hui", size_hint_y=None, height=60, font_size='18sp', background_color=(0.6, 0.35, 0.7, 1))
        btn.bind(on_press=self.generate)
        main.add_widget(btn)
        main.add_widget(Label(text="Le rapport HTML est généré dans le dossier\nDiabetesReports de votre appareil.", size_hint_y=None, height=80))
        self.add_widget(main)

    def generate(self, instance):
        date_str = datetime.date.today().strftime("%Y-%m-%d")
        path = generate_report_html(date_str)
        pop = Popup(title="Généré", content=Label(text=f"Fichier:\n{path}"), size_hint=(0.9, 0.4))
        pop.open()
