[app]
title = Jarvis Kivy Test
package.name = jarvis-kivy-test
package.domain = org.jarvisai.test
source.dir = .
source.include_exts = py,txt,json
version = 0.1
requirements = python3==3.12.12,hostpython3==3.12.12,kivy==2.3.1
android.permissions = INTERNET
android.api = 35
android.minapi = 26
android.ndk_api = 26
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True
orientation = portrait
fullscreen = 0
p4a.branch = develop
p4a.commit = 0382d27de2f7315ed98e74884bafb30365decdee
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
