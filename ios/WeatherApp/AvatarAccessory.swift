import CoreGraphics
import Foundation

/// Where on the avatar an accessory attaches. Exactly one item can occupy a slot at a time — no
/// stacking (e.g. two hats) yet.
enum AccessorySlot: String, CaseIterable, Codable {
    case head
    case eyes
    case mouth
}

/// One wearable accessory: which slot it occupies and how big it renders relative to the detected
/// face. Its artwork is the pixel sprite named by `sprite`. See `ios/docs/avatar-accessories.md`.
struct AvatarAccessory: Identifiable, Codable, Equatable {
    /// Short, stable, unique slug; what `Preferences` persists.
    let id: String
    let slot: AccessorySlot
    /// Size relative to the detected face width, e.g. `1.3` renders 1.3x as wide as the face.
    let widthFraction: Double
    /// Fine-tuning offset from the slot's anchor point, in face-width units. `.zero` means
    /// "exactly at the anchor" — positive `width`/`height` nudge right/down in view space.
    var anchorOffset: CGSize = .zero
}

extension AvatarAccessory {
    /// The catalog, in the order the ◀/▶ picker cycles through it. Colour options are separate
    /// items (e.g. `cap`, `cap-black`, `cap-navy`) so each keeps a stable id in `Preferences`.
    /// The original nine ids are unchanged so saved selections still load.
    static let catalog: [AvatarAccessory] = {
        let cap = (width: 1.15, offset: CGSize(width: 0, height: -0.3))
        let beanie = (width: 1.2, offset: CGSize(width: 0, height: -0.22))
        let bucket = (width: 1.3, offset: CGSize(width: 0, height: -0.3))
        return [
            AvatarAccessory(id: "partyhat", slot: .head, widthFraction: 1.3, anchorOffset: CGSize(width: 0, height: -0.35)),
            AvatarAccessory(id: "cap", slot: .head, widthFraction: cap.width, anchorOffset: cap.offset),
            AvatarAccessory(id: "cap-black", slot: .head, widthFraction: cap.width, anchorOffset: cap.offset),
            AvatarAccessory(id: "cap-navy", slot: .head, widthFraction: cap.width, anchorOffset: cap.offset),
            AvatarAccessory(id: "beanie", slot: .head, widthFraction: beanie.width, anchorOffset: beanie.offset),
            AvatarAccessory(id: "beanie-mustard", slot: .head, widthFraction: beanie.width, anchorOffset: beanie.offset),
            AvatarAccessory(id: "beanie-pink", slot: .head, widthFraction: beanie.width, anchorOffset: beanie.offset),
            AvatarAccessory(id: "buckethat", slot: .head, widthFraction: bucket.width, anchorOffset: bucket.offset),
            AvatarAccessory(id: "buckethat-olive", slot: .head, widthFraction: bucket.width, anchorOffset: bucket.offset),
            AvatarAccessory(id: "fedora", slot: .head, widthFraction: 1.35, anchorOffset: CGSize(width: 0, height: -0.32)),

            AvatarAccessory(id: "roundglasses", slot: .eyes, widthFraction: 0.9),
            AvatarAccessory(id: "shades", slot: .eyes, widthFraction: 0.95),
            AvatarAccessory(id: "aviators", slot: .eyes, widthFraction: 0.95),
            AvatarAccessory(id: "cateye", slot: .eyes, widthFraction: 0.95),
            AvatarAccessory(id: "heartglasses", slot: .eyes, widthFraction: 0.95),
            AvatarAccessory(id: "monocle", slot: .eyes, widthFraction: 0.35, anchorOffset: CGSize(width: 0.18, height: 0.02)),

            AvatarAccessory(id: "cigarette", slot: .mouth, widthFraction: 0.25, anchorOffset: CGSize(width: 0.2, height: 0)),
            AvatarAccessory(id: "pipe", slot: .mouth, widthFraction: 0.3, anchorOffset: CGSize(width: 0.2, height: 0.08)),
            AvatarAccessory(id: "lollipop", slot: .mouth, widthFraction: 0.22, anchorOffset: CGSize(width: 0.05, height: 0.05)),
            AvatarAccessory(id: "bubblegum", slot: .mouth, widthFraction: 0.3, anchorOffset: CGSize(width: 0, height: 0.04)),
        ]
    }()

    /// All catalog items for `slot`, in catalog order.
    static func options(for slot: AccessorySlot) -> [AvatarAccessory] {
        catalog.filter { $0.slot == slot }
    }

    /// The first catalog item with the given `id`, or `nil` if no such item exists. Safe to call
    /// with untrusted input (e.g. a value read back from `UserDefaults`) — never crashes.
    static func accessory(id: String) -> AvatarAccessory? {
        catalog.first { $0.id == id }
    }

    /// Steps `currentID` to the next (`forward: true`) or previous (`forward: false`) choice in
    /// the cycle `nil -> options[0] -> options[1] -> ... -> options[n-1] -> nil -> ...` for the
    /// given slot's `options(for:)` list. Returns `nil` if the slot has no options at all.
    ///
    /// Modular arithmetic: the cycle has `options.count + 1` positions (the `+1` is the "NONE"
    /// position, which `currentID == nil` maps to as index `options.count`). Stepping adds or
    /// subtracts 1 and wraps with a non-negative modulo (`((x % n) + n) % n`), since Swift's `%`
    /// can return a negative result for a negative left-hand operand.
    static func cycledAccessoryID(currentID: String?, slot: AccessorySlot, forward: Bool) -> String? {
        let options = options(for: slot)
        guard !options.isEmpty else { return nil }

        let noneIndex = options.count
        let cycleLength = options.count + 1
        let currentIndex = currentID.flatMap { id in options.firstIndex { $0.id == id } } ?? noneIndex

        let step = forward ? 1 : -1
        let rawNext = (currentIndex + step) % cycleLength
        let nextIndex = (rawNext + cycleLength) % cycleLength

        return nextIndex == noneIndex ? nil : options[nextIndex].id
    }
}

extension AvatarAccessory {
    /// The pixel sprite `AvatarView` draws for this accessory. Not part of `Codable` — purely a
    /// UI-layer lookup from `id` to art, kept separate from the persisted shape above.
    var sprite: PixelSpriteKind {
        switch id {
        case "partyhat": .accessoryPartyHat
        case "cap": .accessoryCap
        case "cap-black": .accessoryCapBlack
        case "cap-navy": .accessoryCapNavy
        case "beanie": .accessoryBeanie
        case "beanie-mustard": .accessoryBeanieMustard
        case "beanie-pink": .accessoryBeaniePink
        case "buckethat": .accessoryBucketHat
        case "buckethat-olive": .accessoryBucketHatOlive
        case "fedora": .accessoryFedora
        case "roundglasses": .accessoryRoundGlasses
        case "shades": .accessoryShades
        case "aviators": .accessoryAviators
        case "cateye": .accessoryCatEye
        case "heartglasses": .accessoryHeartGlasses
        case "monocle": .accessoryMonocle
        case "cigarette": .accessoryCigarette
        case "pipe": .accessoryPipe
        case "lollipop": .accessoryLollipop
        case "bubblegum": .accessoryBubblegum
        default: .accessoryPartyHat
        }
    }

    /// Short label for the picker, upper-cased by the pixel font.
    var displayName: String {
        switch id {
        case "partyhat": "Party hat"
        case "cap": "Red cap"
        case "cap-black": "Black cap"
        case "cap-navy": "Navy cap"
        case "beanie": "Blue beanie"
        case "beanie-mustard": "Gold beanie"
        case "beanie-pink": "Pink beanie"
        case "buckethat": "Bucket hat"
        case "buckethat-olive": "Olive bucket"
        case "fedora": "Fedora"
        case "roundglasses": "Round specs"
        case "shades": "Shades"
        case "aviators": "Aviators"
        case "cateye": "Cat-eye"
        case "heartglasses": "Hearts"
        case "monocle": "Monocle"
        case "cigarette": "Cigarette"
        case "pipe": "Pipe"
        case "lollipop": "Lollipop"
        case "bubblegum": "Bubblegum"
        default: id.capitalized
        }
    }
}
