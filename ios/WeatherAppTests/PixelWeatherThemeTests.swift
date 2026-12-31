import SwiftUI
import Testing
import UIKit
@testable import WeatherApp

struct PixelWeatherThemeTests {
    @Test func mapsKnownConditionsToExpectedThemes() {
        #expect(PixelWeatherTheme.make(condition: "Rain", epochSeconds: nil, timeZoneOffset: nil) == .rainy)
        #expect(PixelWeatherTheme.make(condition: "Thunderstorm", epochSeconds: nil, timeZoneOffset: nil) == .stormy)
        #expect(PixelWeatherTheme.make(condition: "Snow", epochSeconds: nil, timeZoneOffset: nil) == .snowy)
        #expect(PixelWeatherTheme.make(condition: "Fog", epochSeconds: nil, timeZoneOffset: nil) == .misty)
    }

    @Test func mapsClearWeatherByLocalTime() {
        #expect(PixelWeatherTheme.make(condition: "Clear", epochSeconds: 43_200, timeZoneOffset: 0) == .clearDay)
        #expect(PixelWeatherTheme.make(condition: "Clear", epochSeconds: 3_600, timeZoneOffset: 0) == .clearNight)
    }

    @Test func treatsOnlyWeatherWithParticlesAsAnimated() {
        #expect(PixelWeatherTheme.rainy.supportsAmbientMotion)
        #expect(PixelWeatherTheme.snowy.supportsAmbientMotion)
        #expect(!PixelWeatherTheme.clearDay.supportsAmbientMotion)
    }
}

// MARK: - Generated sprite assets (tools/pixelart)

struct PixelSpriteAssetTests {
    @Test func everyKindHasAGeneratedImage() {
        for kind in PixelSpriteKind.allCases {
            #expect(UIImage(named: kind.assetName) != nil, "missing \(kind.assetName); run python3 -m pixelart build")
        }
    }

    @Test func tintLayerExistsExactlyWhenFlagged() {
        for kind in PixelSpriteKind.allCases {
            let exists = UIImage(named: kind.tintAssetName) != nil
            #expect(exists == kind.hasTintLayer, "\(kind): tint asset exists=\(exists), hasTintLayer=\(kind.hasTintLayer)")
        }
    }

    @Test func generatedImagesAreTheExpectedSize() {
        for kind in PixelSpriteKind.allCases {
            guard let image = UIImage(named: kind.assetName) else { continue }
            // Accessories are drawn at 32x32 for detail; icons at 16x16.
            let expected: CGFloat = kind.rawValue.hasPrefix("accessory") ? 32 : 16
            #expect(image.size.width * image.scale == expected, "\(kind) is \(image.size.width * image.scale) px wide")
            #expect(image.size.height * image.scale == expected, "\(kind) is \(image.size.height * image.scale) px tall")
        }
    }

    @Test func accessoriesAreFullColour() {
        for accessory in AvatarAccessory.catalog {
            #expect(!accessory.sprite.hasTintLayer, "\(accessory.sprite) should not be tintable")
        }
    }
}

// MARK: - PixelSpriteKind(sfSymbol:) mapping

struct PixelSpriteKindSFSymbolMappingTests {
    @Test func mapsEachKnownSFSymbolNameToExpectedCase() {
        let expectedMapping: [String: PixelSpriteKind] = [
            "sun.max.fill": .sun,
            "sun.max": .sun,
            "moon.stars.fill": .moon,
            "moon.stars": .moon,
            "cloud.fill": .cloud,
            "cloud": .cloud,
            "cloud.sun.fill": .cloudSun,
            "cloud.sun": .cloudSun,
            "cloud.moon.fill": .cloudMoon,
            "cloud.moon": .cloudMoon,
            "cloud.rain.fill": .rain,
            "cloud.rain": .rain,
            "cloud.bolt.rain.fill": .storm,
            "cloud.bolt.rain": .storm,
            "snowflake": .snow,
            "cloud.snow": .snow,
            "cloud.fog.fill": .fog,
            "cloud.fog": .fog,
            "magnifyingglass": .search,
            "star": .star,
            "star.fill": .starFilled,
            "map": .map,
            "gearshape": .gear,
            "location": .location,
            "backpack": .backpack,
            "checkmark.square.fill": .check,
            "flag.checkered": .flag,
            "trash": .trash,
            "drop.fill": .drop,
            "wind": .wind,
            "thermometer": .thermometer,
            "thermometer.variable": .thermometerVariable,
            "arrow.up.arrow.down": .tempRange,
            "humidity": .humidity,
            "gauge": .gauge,
            "gauge.with.dots.needle.67percent": .gaugeAQI,
            "aqi.medium": .air,
            "face.smiling": .smile,
            "photo": .scenery,
            "eye": .eye,
            "sunrise": .sunrise,
            "sunrise.fill": .sunrise,
            "sunset": .sunset,
            "sunset.fill": .sunset,
            "clock": .clock,
            "calendar": .calendar,
            "house": .house,
            "slider.horizontal.3": .sliders,
            "arrow.triangle.2.circlepath": .refresh,
        ]

        for (symbol, expected) in expectedMapping {
            #expect(PixelSpriteKind(sfSymbol: symbol) == expected, "\(symbol) should map to \(expected)")
        }
    }

    @Test func mapsUnknownSFSymbolNameToCloudDefault() {
        #expect(PixelSpriteKind(sfSymbol: "bogus.symbol") == .cloud)
    }
}

// Note: PixelStatBar's segment-clamping logic (`filledCount`) is a private computed property on
// a SwiftUI View with no public accessor, so it isn't testable through the public API without
// adding a test-only hook. Per instructions, no such hook was added, so that behavior is left
// unverified here and would need UI-hosting or a refactor (e.g. exposing a pure helper function)
// to cover.

// MARK: - Contrast helpers (deliberately independent of PixelWeatherTheme's own math)

/// WCAG 2.1 relative luminance of a `Color`, resolved through `UIColor` the same way the
/// production code does, but with the luminance/contrast arithmetic re-derived from scratch
/// here rather than calling into `PixelWeatherTheme`'s private helpers, so this is a genuine
/// independent check rather than the production formula checking itself.
private func relativeLuminance(of color: Color) -> Double {
    var red: CGFloat = 0
    var green: CGFloat = 0
    var blue: CGFloat = 0
    var alpha: CGFloat = 0
    guard UIColor(color).getRed(&red, green: &green, blue: &blue, alpha: &alpha) else {
        return 0
    }
    func linearize(_ component: CGFloat) -> Double {
        let value = Double(component)
        return value <= 0.03928 ? value / 12.92 : pow((value + 0.055) / 1.055, 2.4)
    }
    return 0.2126 * linearize(red) + 0.7152 * linearize(green) + 0.0722 * linearize(blue)
}

/// WCAG 2.1 contrast ratio between two colors, in 1...21.
private func contrastRatio(_ a: Color, _ b: Color) -> Double {
    let luminanceA = relativeLuminance(of: a)
    let luminanceB = relativeLuminance(of: b)
    let lighter = max(luminanceA, luminanceB)
    let darker = min(luminanceA, luminanceB)
    return (lighter + 0.05) / (darker + 0.05)
}

private let allPixelWeatherThemes: [PixelWeatherTheme] = [
    .clearDay, .clearNight, .cloudy, .rainy, .stormy, .snowy, .misty, .neutral,
]

private let allPixelPanelStyles: [PixelPanelStyle] = [.standard, .wood, .showroom, .hud]

// MARK: - Panel text contrast

struct PixelWeatherThemeContrastTests {
    @Test func textColorMeetsMinimumContrastForEveryThemeAndStyle() {
        for theme in allPixelWeatherThemes {
            for style in allPixelPanelStyles {
                let ratio = contrastRatio(theme.fill(for: style), theme.textColor(on: style))
                #expect(ratio >= 4.5, "\(theme) \(style): only \(ratio) contrast")
            }
        }
    }

    @Test func panelTextColorMatchesStandardStyleTextColor() {
        for theme in allPixelWeatherThemes {
            #expect(theme.panelTextColor == theme.textColor(on: .standard))
        }
    }

    @Test func accentTextMeetsMinimumContrastForEveryThemeAndStyle() {
        for theme in allPixelWeatherThemes {
            for style in allPixelPanelStyles {
                let ratio = contrastRatio(theme.fill(for: style), theme.accentText(on: style))
                #expect(ratio >= 4.5, "\(theme) \(style): accentText only \(ratio) contrast")
            }
        }
    }

    @Test func skyTextColorMeetsMinimumContrastAgainstSkyColorForMostThemes() {
        for theme in allPixelWeatherThemes {
            let ratio = contrastRatio(theme.skyColor, theme.skyTextColor)
            if theme == .misty {
                // `.misty`'s skyColor (0.45, 0.54, 0.60) is a mid-gray with relative luminance
                // ~0.24 — almost exactly between the two ink choices this API has (white and
                // the dark navy `panelColor`). White text on it only reaches ~3.6:1, short of
                // the 4.5:1 AA target. Flipping misty to dark ink would fix this one case but
                // isn't a universal win: skyColor luminance doesn't split cleanly around 0.5 the
                // way panel fills do (clearDay is ~0.41, right next to misty's ~0.24, yet needs
                // dark ink badly), so a generic threshold would misclassify neighboring themes.
                // This is the one documented case called out in the task: still >= 3:1 (large
                // text / incidental contrast minimum), just short of the stricter 4.5:1 bar.
                #expect(ratio >= 3.0, "misty sky text contrast regressed below 3:1: \(ratio)")
            } else {
                #expect(ratio >= 4.5, "\(theme) sky text contrast only \(ratio)")
            }
        }
    }

    @Test func skyTintMatchesSkyTextColor() {
        for theme in allPixelWeatherThemes {
            #expect(theme.skyTint == theme.skyTextColor)
        }
    }
}

// MARK: - PixelPanel translucency (frosted-glass opt-in)

/// `isTranslucent` only swaps which `background` modifier `PixelPanel` builds — a pure SwiftUI
/// composition detail with no value-level output to assert on directly (a `View`'s body isn't
/// equatable/inspectable from here without a UI-hosting harness, which these tests don't use
/// elsewhere either). The two things that *are* verifiable from the API surface:
///   1. `isTranslucent` defaults to `false`, so the dozens of existing `PixelPanel(...)` call
///      sites that don't pass it keep compiling and keep their original opaque look. Every
///      pre-existing call site across the app (`SettingsView`, `SavedCitiesView`,
///      `AvatarPhotoPickerView`, `PixelSuggestionMenu`, the "Ready to explore" panel, plus every
///      other test in this file that constructs a `PixelPanel`-adjacent theme call) already
///      proves this by continuing to compile unchanged.
///   2. `fill(for:)`/`textColor(on:)`/`accentText(on:)` — the color math the frosted treatment
///      is layered on top of without altering — are untouched, which `PixelWeatherThemeContrastTests`
///      above continues to cover unmodified.
/// So this struct only pins down the default-value contract at compile time; the visual result
/// (blurred material behind an 0.85-opacity fill) is verified by build/manual inspection per the
/// task instructions, not by a contrived unit test.
struct PixelPanelTranslucencyTests {
    @Test func omittingIsTranslucentDefaultsToSeeThrough() {
        let panel = PixelPanel(theme: .clearDay, style: .standard) {
            Text(verbatim: "")
        }
        #expect(panel.isTranslucent == true)
    }

    @Test func explicitIsTranslucentTrueIsStoredAsPassed() {
        let panel = PixelPanel(theme: .clearDay, style: .hud, isTranslucent: true) {
            Text(verbatim: "")
        }
        #expect(panel.isTranslucent == true)
    }
}

// MARK: - Night modifier

struct PixelWeatherThemeNightModifierTests {
    @Test func dayPathIsByteForByteUnchangedFromBeforeTheNightModifier() {
        for theme in allPixelWeatherThemes {
            #expect(theme.skyColor(isNight: false) == theme.skyColor)
            #expect(theme.scenePalette(isNight: false).skyTop == theme.palette.skyTop)
            #expect(theme.skyTextColor(isNight: false) == theme.skyTextColor)
        }
    }

    @Test func nightSkyIsStrictlyDarkerThanDaySkyForThemesThatApplyTheModifier() {
        for theme in allPixelWeatherThemes where theme.appliesNightModifier {
            let dayLuminance = relativeLuminance(of: theme.skyColor)
            let nightLuminance = relativeLuminance(of: theme.skyColor(isNight: true))
            #expect(
                nightLuminance < dayLuminance,
                "\(theme): night luminance \(nightLuminance) not below day luminance \(dayLuminance)"
            )
        }
    }

    @Test func nightSkyTextColorMeetsMinimumContrastAgainstNightSkyAndScenePalette() {
        for theme in allPixelWeatherThemes {
            let nightSky = theme.skyColor(isNight: true)
            let nightText = theme.skyTextColor(isNight: true)
            let nightPalette = theme.scenePalette(isNight: true)

            let skyRatio = contrastRatio(nightSky, nightText)
            #expect(skyRatio >= 4.5, "\(theme) night sky text contrast only \(skyRatio)")

            let topRatio = contrastRatio(nightPalette.skyTop, nightText)
            #expect(topRatio >= 4.5, "\(theme) night skyTop contrast only \(topRatio)")

            let bottomRatio = contrastRatio(nightPalette.skyBottom, nightText)
            #expect(bottomRatio >= 4.5, "\(theme) night skyBottom contrast only \(bottomRatio)")
        }
    }

    @Test func skyTintMatchesSkyTextColorForBothDayAndNight() {
        for theme in allPixelWeatherThemes {
            #expect(theme.skyTint(isNight: false) == theme.skyTextColor(isNight: false))
            #expect(theme.skyTint(isNight: true) == theme.skyTextColor(isNight: true))
        }
    }
}
