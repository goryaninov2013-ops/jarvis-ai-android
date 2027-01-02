"""Isolated Kivy/SDL startup test; intentionally excludes all Jarvis modules and text input."""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label


class StartupTestApp(App):
    def build(self):
        root = BoxLayout(orientation="vertical", padding=24)
        root.add_widget(Label(
            text="KIVY / SDL STARTUP TEST OK\n\n"
                 "This screen tests the Android SDL activity without "
                 "Jarvis code or the soft keyboard.",
            halign="center",
            valign="middle",
        ))
        return root


if __name__ == "__main__":
    StartupTestApp().run()
