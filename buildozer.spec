[app]
title = Jarvis AI
package.name = jarvisai
package.domain = org.jarvisai
source.dir = .
source.include_exts = py,txt,json
version = 1.2
# Kivy 2.3.1 fixes the glShaderSource typedef mismatch in Kivy 2.3.0
# (upstream fix #8917), which caused the Android NDK clang build to fail.
# Keep target Python and hostpython pinned to the supported 3.12 line.
requirements = python3==3.12.12,hostpython3==3.12.12,kivy==2.3.1,requests
android.permissions = INTERNET
android.api = 35
# minapi must equal ndk_api: p4a refuses to package the APK when --minsdk
# differs from the NDK API the dist was compiled against.
android.minapi = 26
android.ndk_api = 26
# Build both 64-bit and 32-bit ARM variants. Some Android 12 devices,
# including certain regional firmware variants, expose only a 32-bit ABI.
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True
orientation = portrait
fullscreen = 0

# Pin p4a to the upstream fix for stale/corrupted build virtualenvs:
# recreate the venv and skip the unsafe pip self-upgrade.
p4a.branch = develop
p4a.commit = 0382d27de2f7315ed98e74884bafb30365decdee
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
