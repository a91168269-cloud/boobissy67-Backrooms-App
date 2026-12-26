[app]
title = TMLB Backrooms
package.name = tmlbbackrooms
package.domain = org.tmlb

source.dir = BackroomsApp
source.include_exts = py,png,jpg,kv,atlas,wav,ogg,flac

version = 0.1
requirements = python3,kivy==2.3.0,sdl2_mixer

orientation = landscape
fullscreen = 1

android.archs = arm64-v8a
android.api = 34
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0