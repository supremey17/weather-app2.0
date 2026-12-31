"""Pixel-art asset generator for WeatherApp2.0.

Python is the source of truth for every static sprite in the app. `python -m pixelart build`
renders them into ios/WeatherApp/Assets.xcassets and writes a small generated Swift file, so
the Swift code only ever loads images by name. See tools/pixelart/README.md.
"""
