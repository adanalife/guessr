#if canImport(SwiftUI)
    import Foundation
    import Testing

    @testable import GuessrKit

    @Test func emoteURLUsesAThirdPartyURLAsIs() {
        #expect(emoteURL("25")?.absoluteString == "https://static-cdn.jtvnw.net/emoticons/v2/25/default/dark/2.0")
        let sevenTV = "https://cdn.7tv.app/emote/01FHPDFPMG000DWASEV07BSCYM/2x.gif"
        #expect(emoteURL(sevenTV)?.absoluteString == sevenTV)
    }
#endif
