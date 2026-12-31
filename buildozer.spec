[app]
title = Jarvis AI
package.name = jarvisai
package.domain = org.jarvisai
source.dir = .
source.include_exts = py,txt,json
version = 1.2
requirements = python3,kivy==2.3.0,requests
android.permissions = INTERNET
android.api = 35
android.minapi = 24
android.ndk_api = 24
android.archs = arm64-v8a
android.build_tools_version = 35.0.0
android.accept_sdk_license = True
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1
