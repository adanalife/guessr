#if canImport(SwiftUI)
    import Foundation
    import Testing

    @testable import GuessrKit

    @Test func emoteURLPicksTheCDNByIdPrefix() {
        #expect(emoteURL("25")?.absoluteString == "https://static-cdn.jtvnw.net/emoticons/v2/25/default/dark/2.0")
        #expect(emoteURL("bttv:5f1b0186cf6d2144653d2970")?.absoluteString == "https://cdn.betterttv.net/emote/5f1b0186cf6d2144653d2970/2x")
    }
#endif
