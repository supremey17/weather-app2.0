import SwiftUI
import UIKit

/// Every icon concept the app needs, standing in for the SF Symbols that used to be here.
/// Each case maps to one 16x16 sprite drawn in Python under `tools/pixelart` and shipped as
/// generated PNGs named `px-<rawValue>` (plus `px-<rawValue>-tint` for recolourable ones).
enum PixelSpriteKind: String, CaseIterable {
    // Weather
    case sun
    case moon
    case cloud
    case cloudSun
    case cloudMoon
    case rain
    case snow
    case storm
    case fog

    // UI and metrics
    case search
    case star
    case starFilled
    case map
    case gear
    case location
    case backpack
    case check
    case flag
    case trash
    case close
    case drop
    case wind
    case thermometer
    case thermometerVariable
    case tempRange
    case humidity
    case gauge
    case gaugeAQI
    case eye
    case sunrise
    case sunset
    case clock
    case calendar
    case house
    case sliders
    case refresh
    case air
    case smile
    case scenery

    // Avatar accessories (see `AvatarAccessory.sprite`): full-color 32x32 sprites with no tint layer.
    case accessoryPartyHat
    case accessoryCap
    case accessoryCapBlack
    case accessoryCapNavy
    case accessoryBeanie
    case accessoryBeanieMustard
    case accessoryBeaniePink
    case accessoryBucketHat
    case accessoryBucketHatOlive
    case accessoryFedora
    case accessoryRoundGlasses
    case accessoryShades
    case accessoryAviators
    case accessoryCatEye
    case accessoryHeartGlasses
    case accessoryMonocle
    case accessoryCigarette
    case accessoryPipe
    case accessoryLollipop
    case accessoryBubblegum

    /// Maps the SF Symbol names previously used across the app onto the closest original sprite,
    /// so call sites that stored a symbol string (e.g. `DetailItem.symbol`) keep working.
    init(sfSymbol: String) {
        switch sfSymbol {
        case "sun.max.fill", "sun.max": self = .sun
        case "moon.stars.fill", "moon.stars": self = .moon
        case "cloud.fill", "cloud": self = .cloud
        case "cloud.sun.fill", "cloud.sun": self = .cloudSun
        case "cloud.moon.fill", "cloud.moon": self = .cloudMoon
        case "cloud.rain.fill", "cloud.rain": self = .rain
        case "cloud.bolt.rain.fill", "cloud.bolt.rain": self = .storm
        case "snowflake", "cloud.snow": self = .snow
        case "cloud.fog.fill", "cloud.fog": self = .fog
        case "magnifyingglass": self = .search
        case "star": self = .star
        case "star.fill": self = .starFilled
        case "map": self = .map
        case "gearshape": self = .gear
        case "location": self = .location
        case "backpack": self = .backpack
        case "checkmark.square.fill": self = .check
        case "flag.checkered": self = .flag
        case "trash": self = .trash
        case "drop.fill": self = .drop
        case "wind": self = .wind
        case "thermometer": self = .thermometer
        case "thermometer.variable": self = .thermometerVariable
        case "arrow.up.arrow.down": self = .tempRange
        case "humidity": self = .humidity
        case "gauge": self = .gauge
        case "gauge.with.dots.needle.67percent": self = .gaugeAQI
        case "aqi.medium": self = .air
        case "face.smiling": self = .smile
        case "photo": self = .scenery
        case "eye": self = .eye
        case "sunrise", "sunrise.fill": self = .sunrise
        case "sunset", "sunset.fill": self = .sunset
        case "clock": self = .clock
        case "calendar": self = .calendar
        case "house": self = .house
        case "slider.horizontal.3": self = .sliders
        case "arrow.triangle.2.circlepath": self = .refresh
        default: self = .cloud
        }
    }
}

extension PixelSpriteKind {
    /// The generated asset holding this sprite's fixed-colour pixels. All sprite art is drawn in
    /// Python (`tools/pixelart`) and rendered into `Assets.xcassets/PixelSprites`; nothing here
    /// paints pixels by hand any more. To change a sprite, edit the Python and re-run
    /// `python3 -m pixelart build`.
    var assetName: String { "px-\(rawValue)" }

    /// The generated white mask of this sprite's recolourable pixels. Only exists when
    /// `hasTintLayer` (in `PixelSpriteAssets.generated.swift`) is true.
    var tintAssetName: String { "px-\(rawValue)-tint" }

    /// Colour used for the tint layer when a caller doesn't pass one.
    static let defaultTint = Color(red: 1.0, green: 0.85, blue: 0.24)
}

/// Renders one `PixelSpriteKind` from its generated assets, scaled with nearest-neighbour sampling
/// so every sprite pixel stays a hard-edged square. The tint layer is drawn first, then the
/// fixed-colour layer (outlines, highlights) on top of it.
/// Purely decorative: callers that convey meaning (toolbar buttons, labeled rows) supply their
/// own accessibility label, since the sprite itself is hidden from assistive technologies.
struct PixelSprite: View {
    let kind: PixelSpriteKind
    var scale: CGFloat = 2
    var tint: Color?
    @ScaledMetric(relativeTo: .body) private var baseUnit: CGFloat = 1

    init(_ kind: PixelSpriteKind, scale: CGFloat = 2, tint: Color? = nil) {
        self.kind = kind
        self.scale = scale
        self.tint = tint
    }

    var body: some View {
        let side = 16 * scale * baseUnit

        ZStack {
            if kind.hasTintLayer {
                Image(kind.tintAssetName)
                    .renderingMode(.template)
                    .resizable()
                    .interpolation(.none)
                    .foregroundStyle(tint ?? PixelSpriteKind.defaultTint)
            }
            Image(kind.assetName)
                .resizable()
                .interpolation(.none)
        }
        .frame(width: side, height: side)
        .accessibilityHidden(true)
    }
}

#Preview {
    ScrollView {
        LazyVGrid(columns: [GridItem(.adaptive(minimum: 48))], spacing: 12) {
            ForEach(PixelSpriteKind.allCases, id: \.self) { kind in
                PixelSprite(kind, scale: 2)
            }
        }
        .padding()
    }
    .background(Color.black)
}
