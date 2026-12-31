# Jarvis AI for Android

Android application built with Kivy and DeepSeek.

## Build

The GitHub Actions workflow **Build Android APK** builds a debug APK on pushes to main and can also be started manually from the Actions tab.

The APK is published as the workflow artifact jarvis-ai-debug-apk.

## Promo video generator

The separate manual workflow **Build Jarvis AI promo video** renders a 15-second MP4 with generated HUD-style scenes, Russian synthetic voice-over, and a subtle electronic background tone.

1. Open Actions → Build Jarvis AI promo video → Run workflow.
2. Optionally enter custom Russian narration and choose an MP4 filename.
3. Download the jarvis-ai-promo-video artifact after the run completes.

The renderer uses FFmpeg, Pillow, and espeak-ng. The voice is offline synthetic speech, not a cloned or studio-recorded voice. This workflow is independent of the Android APK build.

## Project files

Place the application source files in the repository root, including buildozer.spec, main.py, and the jarvis package. The APK workflow expects a valid Buildozer project at the repository root.

## Secrets

Do not commit DeepSeek API keys. Configure the key inside the app at runtime. If a repository secret is needed for a future build step, add it under Settings → Secrets and variables → Actions; never put it in source code.
