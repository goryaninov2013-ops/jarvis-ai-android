"""Minimal Kivy startup test for the Jarvis Android device."""
import os
import sys
import traceback

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label


class StartupTestApp(App):
    def build(self):
        root = BoxLayout(orientation="vertical", padding=24, spacing=16)
        root.add_widget(Label(
            text="KIVY STARTUP TEST OK",
            font_size="24sp",
            halign="center",
            valign="middle",
        ))
        root.add_widget(Label(
            text="Kivy and the Android packaging environment started successfully.\n"
                 "If you can read this screen, the basic APK runtime works.",
            halign="center",
            valign="middle",
        ))
        return root


if __name__ == "__main__":
    try:
        StartupTestApp().run()
    except BaseException:
        details = traceback.format_exc()
        try:
            path = os.path.join(
                os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")),
                "jarvis_kivy_test_error.txt",
            )
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(details)
        except Exception:
            pass
        raise
