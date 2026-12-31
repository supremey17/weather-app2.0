# pixelart: the app's sprites, drawn in Python

Every static pixel sprite in the iOS app (weather icons, UI icons, avatar accessories) is defined
here and rendered into the Xcode asset catalog. Swift only loads the images by name.

## What lives where

| Thing | Made by | Why |
|---|---|---|
| Weather, UI and accessory sprites (16x16) | **Python** (`pixelart/sprites/`) | Static art. Easier to draw, preview and keep consistent in one place. |
| App Store icon | Your image, flattened to RGB by Python | App Store Connect rejects icons with an alpha channel. |
| Rain, snow, lightning, clouds drifting | Swift (`WeatherParticles.swift`, `PixelSkyEffects.swift`) | Live animation driven by the weather and a timer. |
| Backdrops and wandering animals | Swift (`PixelBackgroundScenes.swift`) | Animated every frame (stars twinkle, waves move, animals walk). |
| Big temperature, gauges | Swift | They draw live numbers. |

## Use it

Needs Python 3.10+ and Pillow. On the Mac, in Terminal:

```sh
cd weather-app2.0/tools/pixelart
python3 -m pip install -r requirements.txt   # once
python3 -m pixelart build                    # redraw everything into the asset catalog
python3 -m pixelart check                    # confirm the committed assets are current
```

`build` also writes `preview/sprite-sheet.png`, so you can see every sprite at once without
opening Xcode. Then build the app in Xcode as usual.

## Drawing a sprite

Sprites are 16 rows of 16 characters. Each character is a colour from `pixelart/palette.py`:

- `.` clear, `K` outline, `W` white, plus the named colours in the palette.
- `A` is the **tint layer**. Those pixels are recoloured at runtime with the theme's accent colour
  (the `tint:` argument of `PixelSprite`). Use it for UI icons; leave it out for full-colour art.

Weather sprites in `sprites/weather.py` are built from shapes (`Canvas.disc`, `outline()`,
`shade_bottom()`), so the sun and cloud look the same in every icon that uses them.

To add a sprite: add a `case` to `PixelSpriteKind` in `ios/WeatherApp/PixelSprites.swift`, add a
grid with the same name in one of the sprite files, run `build`. `build` refuses to run if the
Swift enum and the Python sprites don't match.

Never edit `Assets.xcassets/PixelSprites/` or `PixelSpriteAssets.generated.swift` by hand; `build`
deletes and rewrites them.
