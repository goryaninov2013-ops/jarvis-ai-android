# Минимальная диагностика запуска: выполняется до импорта Kivy и модулей Jarvis.
import os
import sys
import threading
import traceback

_STARTUP_STAGE = "python bootstrap"
_DIAGNOSTIC_NAME = "JarvisDiagnostics.txt"
_DIAGNOSTIC_PATHS = []
for _candidate in (
    os.path.join(os.environ.get("EXTERNAL_STORAGE", "/storage/emulated/0"), "Download"),
    "/storage/emulated/0/Download",
    os.path.join(os.environ.get("ANDROID_PRIVATE") or os.path.expanduser("~"), "files"),
    os.path.expanduser("~"),
):
    if _candidate not in _DIAGNOSTIC_PATHS:
        _DIAGNOSTIC_PATHS.append(_candidate)
_STARTUP_LOG = os.path.join(
    os.environ.get("ANDROID_PRIVATE") or os.path.expanduser("~"),
    _DIAGNOSTIC_NAME,
)


def _startup_log(message, exception=None):
    details = (
        "\\n--- Jarvis startup diagnostic ---\\n"
        + "Stage: " + str(_STARTUP_STAGE) + "\\n"
        + str(message) + "\\n"
    )
    if exception is not None:
        details += "".join(traceback.format_exception(
            type(exception), exception, exception.__traceback__
        ))
    for folder in _DIAGNOSTIC_PATHS:
        try:
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, _DIAGNOSTIC_NAME), "a", encoding="utf-8") as handle:
                handle.write(details)
        except Exception:
            continue


def _startup_exception(exc_type, exc_value, exc_tb):
    try:
        with open(_STARTUP_LOG, "a", encoding="utf-8") as handle:
            handle.write("\\nUNHANDLED STARTUP EXCEPTION\\n")
            handle.write("Stage: " + str(_STARTUP_STAGE) + "\\n")
            handle.write("".join(traceback.format_exception(exc_type, exc_value, exc_tb)))
    except Exception:
        pass
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = _startup_exception
try:
    if hasattr(threading, "excepthook"):
        threading.excepthook = lambda args: _startup_exception(
            args.exc_type, args.exc_value, args.exc_traceback
        )
except Exception:
    pass

try:
    import faulthandler
    _fault_handle = open(_STARTUP_LOG, "a", encoding="utf-8")
    faulthandler.enable(file=_fault_handle, all_threads=True)
except Exception as _diagnostic_error:
    _startup_log("Could not enable faulthandler", _diagnostic_error)

_startup_log("Diagnostic bootstrap installed")

_STARTUP_STAGE = "standard library imports"
import json
import re
from datetime import datetime

_STARTUP_STAGE = "Kivy imports"
from kivy.app import App
from kivy.clock import mainthread
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

_STARTUP_STAGE = "Jarvis module imports"
try:
    from jarvis.ai_provider import ask_model, DEFAULT_PROVIDER
    from jarvis.router import classify_task
    from jarvis.checker import check_code
    from jarvis.storage import save_history, load_history, load_conversation, save_conversation, clear_conversation
except BaseException as _import_error:
    _startup_log("Jarvis module import failed", _import_error)
    raise

_STARTUP_STAGE = "Kivy window initialization"
Window.size = (400, 700)
_startup_log("Imports completed successfully")


class JarvisApp(App):
    def _write_diagnostic(self, details):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            path = os.path.join(self.user_data_dir, "jarvis_startup_error.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(details)
            return path
        except Exception:
            return "не удалось записать файл журнала"

    def build(self):
        try:
            return self._build_ui()
        except Exception:
            details = traceback.format_exc()
            path = self._write_diagnostic(details)
            message = "Jarvis не смог запустить интерфейс.\n\n"
            message += details[-7000:] + "\n\nЖурнал: " + path
            label = Label(text=message, size_hint_y=None, halign="left", valign="top")
            label.bind(width=lambda instance, width: setattr(instance, "text_size", (width, None)))
            label.bind(texture_size=lambda instance, size: setattr(instance, "height", size[1]))
            scroll = ScrollView()
            scroll.add_widget(label)
            return scroll

    def _build_ui(self):
        self.data_dir = self.user_data_dir
        self.settings_file = os.path.join(self.data_dir, "settings.json")
        self.api_key = self._load_setting("api_key", "")
        self.openai_api_key = self._load_setting("openai_api_key", "")
        self.gigachat_api_key = self._load_setting("gigachat_api_key", "")
        self.provider = self._load_setting("provider", DEFAULT_PROVIDER)
        if self.provider not in ("deepseek", "gigachat", "openai"):
            self.provider = DEFAULT_PROVIDER
        self.sandbox_url = self._load_setting("sandbox_url", "")
        self.obsidian_inbox = self._load_setting("obsidian_inbox", "")
        self.last_code = ""
        self.busy = False
        self.conversation = load_conversation(self.data_dir)

        root = BoxLayout(orientation="vertical", padding=10, spacing=8)
        top = BoxLayout(size_hint_y=None, height=48, spacing=5)
        self.mode_spinner = Spinner(text="Авто", values=("Авто", "Чат", "Код"), size_hint_x=0.35)
        top.add_widget(self.mode_spinner)
        key_button = Button(text="Ключ API", size_hint_x=0.25)
        key_button.bind(on_press=self.open_settings)
        top.add_widget(key_button)
        clear_button = Button(text="Новый чат", size_hint_x=0.25)
        clear_button.bind(on_press=self.on_clear_context)
        top.add_widget(clear_button)
        self.send_btn = Button(text="Отправить", size_hint_x=0.25)
        self.send_btn.bind(on_press=self.on_send)
        top.add_widget(self.send_btn)
        root.add_widget(top)

        self.input_field = TextInput(multiline=True, size_hint_y=None, height=100, hint_text="Введите запрос…")
        root.add_widget(self.input_field)

        actions = BoxLayout(size_hint_y=None, height=44, spacing=5)
        self.check_btn = Button(text="Проверить последний код", disabled=True)
        self.check_btn.bind(on_press=self.on_check_code)
        actions.add_widget(self.check_btn)
        root.add_widget(actions)

        self.output_label = Label(text="Jarvis готов. Для начала настройте API-ключ.", size_hint_y=None,
                                  text_size=(360, None), valign="top", halign="left")
        self.output_label.bind(texture_size=self.output_label.setter("size"))
        output_scroll = ScrollView()
        output_scroll.add_widget(self.output_label)
        root.add_widget(output_scroll)

        self.history_label = Label(text="", size_hint_y=None, text_size=(360, None), valign="top", halign="left")
        self.history_label.bind(texture_size=self.history_label.setter("size"))
        history_scroll = ScrollView(size_hint_y=0.22)
        history_scroll.add_widget(self.history_label)
        root.add_widget(history_scroll)
        self.update_history_display()
        return root

    def _load_setting(self, key, default):
        try:
            with open(self.settings_file, "r", encoding="utf-8") as handle:
                return json.load(handle).get(key, default)
        except (OSError, ValueError, TypeError):
            return default

    def _save_settings(self):
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.settings_file, "w", encoding="utf-8") as handle:
            json.dump({"api_key": self.api_key, "openai_api_key": self.openai_api_key,
                       "gigachat_api_key": self.gigachat_api_key, "provider": self.provider,
                       "sandbox_url": self.sandbox_url,
                       "obsidian_inbox": self.obsidian_inbox}, handle, ensure_ascii=False, indent=2)

    def open_settings(self, *_):
        panel = BoxLayout(orientation="vertical", padding=10, spacing=6)
        provider_names = {"deepseek": "DeepSeek", "gigachat": "GigaChat", "openai": "OpenAI"}
        provider_input = Spinner(text=provider_names.get(self.provider, "DeepSeek"),
                                  values=("DeepSeek", "GigaChat", "OpenAI"), size_hint_y=None, height=44)
        key_input = TextInput(text=self.api_key, password=True, multiline=False,
                              hint_text="API-ключ DeepSeek")
        gigachat_key_input = TextInput(text=self.gigachat_api_key, password=True, multiline=False,
                                       hint_text="Ключ авторизации GigaChat (необязательно)")
        openai_key_input = TextInput(text=self.openai_api_key, password=True, multiline=False,
                                     hint_text="API-ключ OpenAI (необязательно)")
        sandbox_input = TextInput(text=self.sandbox_url, multiline=False,
                                  hint_text="URL песочницы, например http://192.168.1.10:8000/run_code")
        obsidian_input = TextInput(text=self.obsidian_inbox, multiline=False,
                                   hint_text="Необязательный путь к Obsidian Inbox")
        panel.add_widget(Label(text="Провайдер ИИ"))
        panel.add_widget(provider_input)
        panel.add_widget(Label(text="Ключи хранятся в приватной папке приложения."))
        panel.add_widget(key_input)
        panel.add_widget(gigachat_key_input)
        panel.add_widget(openai_key_input)
        panel.add_widget(sandbox_input)
        panel.add_widget(obsidian_input)
        save_button = Button(text="Сохранить", size_hint_y=None, height=44)
        popup = Popup(title="Настройки Jarvis", content=panel, size_hint=(0.92, 0.78))

        def save(*_):
            self.api_key = key_input.text.strip()
            self.openai_api_key = openai_key_input.text.strip()
            self.gigachat_api_key = gigachat_key_input.text.strip()
            self.provider = {"DeepSeek": "deepseek", "GigaChat": "gigachat",
                             "OpenAI": "openai"}.get(provider_input.text, "deepseek")
            self.sandbox_url = sandbox_input.text.strip()
            self.obsidian_inbox = obsidian_input.text.strip()
            try:
                self._save_settings()
                self.append_output("Настройки сохранены.")
                popup.dismiss()
            except OSError as exc:
                self.append_output(f"Не удалось сохранить настройки: {exc}")

        save_button.bind(on_press=save)
        panel.add_widget(save_button)
        popup.open()

    @mainthread
    def append_output(self, text):
        self.output_label.text += "\n\n" + str(text)

    def on_send(self, *_):
        prompt = self.input_field.text.strip()
        if not prompt or self.busy:
            return
        active_key = {"deepseek": self.api_key, "gigachat": self.gigachat_api_key,
                      "openai": self.openai_api_key}.get(self.provider, "")
        if not active_key:
            self.open_settings()
            self.append_output("Сначала укажите API-ключ выбранного провайдера ИИ.")
            return
        selected = self.mode_spinner.text
        task_type = classify_task(prompt) if selected == "Авто" else ("code" if selected == "Код" else "chat")
        self.input_field.text = ""
        self.append_output(f"Ты: {prompt}")
        self.busy = True
        self.send_btn.disabled = True

        def worker():
            result = ask_model(prompt, task_type, self.provider,
                                {"deepseek": self.api_key, "gigachat": self.gigachat_api_key,
                                 "openai": self.openai_api_key},
                                list(self.conversation))
            response_text = result["content"] if result["error"] is None else f"Ошибка: {result['error']}"
            self.finish_query(prompt, task_type, response_text, result["error"] is None)

        threading.Thread(target=worker, daemon=True).start()

    @mainthread
    def finish_query(self, prompt, task_type, response_text, success):
        self.append_output(f"Jarvis: {response_text}")
        if success:
            self.conversation.extend([{"role": "user", "content": prompt},
                                      {"role": "assistant", "content": response_text}])
            self.conversation = self.conversation[-12:]
            if not save_conversation(self.data_dir, self.conversation):
                self.append_output("Предупреждение: не удалось сохранить контекст диалога.")
        if success and task_type == "code":
            self.last_code = self._extract_code(response_text)
            self.check_btn.disabled = not bool(self.last_code)
        entry = {"time": datetime.now().isoformat(), "prompt": prompt,
                 "response": response_text, "task_type": task_type}
        saved = save_history(entry, self.data_dir, self.obsidian_inbox)
        if saved["warnings"]:
            self.append_output("Предупреждение сохранения: " + "; ".join(saved["warnings"]))
        self.update_history_display()
        self.busy = False
        self.send_btn.disabled = False

    def _extract_code(self, text):
        match = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
        return match.group(1).strip() if match else ""

    def on_check_code(self, *_):
        if not self.last_code:
            self.append_output("В ответе не найден блок кода в тройных обратных кавычках.")
            return
        self.check_btn.disabled = True

        def worker():
            result = check_code(self.last_code, self.sandbox_url, "python")
            self.finish_check(result.get("output", ""), result.get("error", ""))

        threading.Thread(target=worker, daemon=True).start()

    @mainthread
    def finish_check(self, output, error):
        self.append_output("Результат проверки:\n" + (str(error) if error else str(output)))
        self.check_btn.disabled = not bool(self.last_code)

    def on_clear_context(self, *_):
        self.conversation = []
        if clear_conversation(self.data_dir):
            self.append_output("Контекст очищен. Начат новый диалог.")
        else:
            self.append_output("Не удалось очистить сохранённый контекст.")

    def update_history_display(self):
        history = load_history(self.data_dir, 10)
        lines = []
        for item in history:
            stamp = str(item.get("time", ""))
            prompt = str(item.get("prompt", "")).replace("\n", " ")
            lines.append(f"{stamp[11:19]}: {prompt[:50]}")
        self.history_label.text = "\n".join(lines) if lines else "История пока пуста."


if __name__ == "__main__":
    try:
        JarvisApp().run()
    except Exception:
        details = traceback.format_exc()
        try:
            app = App.get_running_app()
            target_dir = app.user_data_dir if app else os.path.expanduser("~")
            os.makedirs(target_dir, exist_ok=True)
            with open(os.path.join(target_dir, "jarvis_startup_error.txt"), "w", encoding="utf-8") as handle:
                handle.write(details)
        except Exception:
            pass
        raise
