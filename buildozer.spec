[app]
title = SINA.AI Weather
package.name = sinaaiweather
package.domain = com.sinaai
source.dir = .
source.include_exts = py,kv,png,jpg,atlas
version = 1.0.0
requirements = python3==3.12.10,hostpython3==3.12.10,kivy,kivy_garden.mapview
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE
android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.accept_sdk_license = True
p4a.bootstrap = sdl2
p4a.branch = master
[buildozer]
log_level = 2
warn_on_root = 1
