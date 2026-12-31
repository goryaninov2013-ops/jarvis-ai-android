# Jarvis AI for Android

Android application built with Kivy and DeepSeek.

## Build

The GitHub Actions workflow **Build Android APK** builds a debug APK on pushes to `main` and can also be started manually from the Actions tab.

The APK is published as the workflow artifact `jarvis-ai-debug-apk`.

## Project files

Place the application source files in the repository root, including `buildozer.spec`, `main.py`, and the `jarvis/` package. The workflow expects a valid Buildozer project at the repository root.

## Secrets

Do not commit DeepSeek API keys. Configure the key inside the app at runtime. If a repository secret is needed for a future build step, add it under Settings → Secrets and variables → Actions; never put it in source code.
