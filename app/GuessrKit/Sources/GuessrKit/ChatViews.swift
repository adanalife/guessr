// The chat log's SwiftUI leaves: badge art and chips, emote art, the colors a
// line is drawn in, and a line's context menu. Each takes primitives rather
// than a chat line, so an app with a line type of its own draws with them too.
// Guarded so the rest of the package still builds where SwiftUI doesn't exist.

/// One row of a `UserCard`'s details: a label and its value, already
/// formatted by the app that knows what it means. Outside the SwiftUI guard,
/// so an app's model can build the rows on Linux too.
public struct UserFact: Hashable, Identifiable, Sendable {
    public var label: String
    public var value: String
    public var id: String { label }

    public init(_ label: String, _ value: String) {
        self.label = label
        self.value = value
    }
}

#if canImport(SwiftUI)
    import SwiftUI

    // The module resolves on tvOS and offers no presentation there, so the
    // import alone is not the capability check it is elsewhere.
    #if canImport(Translation) && !os(tvOS)
        import Translation
    #endif

    /// The chat badge icons, fetched once per launch and cached by the art's URL.
    ///
    /// One object for the whole app rather than per line: every line carries the
    /// same handful of badges, so a per-view cache would fetch the moderator icon
    /// once for each moderator who speaks.
    @MainActor @Observable public final class BadgeArt {
        public static let shared = BadgeArt()

        private var sets: BadgeSets = [:]
        private var images: [URL: Image] = [:]
        // Bookkeeping, unobserved: `icon` writes `asked` from inside a body,
        // and a tracked write there would redraw the view that made it.
        @ObservationIgnored private var asked: Set<URL> = []
        @ObservationIgnored private var loaded = false

        /// Reads the badge table from `source`, once. A failure leaves it
        /// unloaded, so the next visit to the chat log tries again — the text
        /// chips show meanwhile.
        public func load(from source: () async throws -> BadgeSets) async {
            guard !loaded, let sets = try? await source() else { return }
            loaded = true
            self.sets = sets
        }

        /// The icon for a badge, or nil while it is still arriving — or for a
        /// badge the platform publishes no art for, which is what the chip is
        /// still for.
        public func icon(_ tag: BadgeTag) -> Image? {
            guard let url = sets.url(for: tag) else { return nil }
            if let art = images[url] { return art }
            guard !asked.contains(url) else { return nil }
            asked.insert(url)
            Task { images[url] = await remoteImage(url, scale: 2) }
            return nil
        }
    }

    /// A badge as its own art when there is some for it, and as a text chip
    /// while the art is arriving or when there is none.
    public struct BadgeMark: View {
        public var tag: BadgeTag
        public init(tag: BadgeTag) { self.tag = tag }

        public var body: some View {
            if let icon = BadgeArt.shared.icon(tag) {
                icon.accessibilityLabel(tag.label)
            } else {
                ColorChip(tag.label, badgeColor(tag.label))
            }
        }
    }

    /// A word in a color: a chat badge, a status marker, a platform's initials.
    public struct ColorChip: View {
        public var text: String
        public var color: Color
        public init(_ text: String, _ color: Color) {
            self.text = text
            self.color = color
        }
        public var body: some View {
            Text(text)
                .font(.caption2.bold())
                .padding(.horizontal, 5).padding(.vertical, 1)
                .background(color.opacity(0.2), in: Capsule())
                .foregroundStyle(color)
        }
    }

    /// A viewer's command and the bot's answer, as one quiet line: who asked,
    /// what they asked, and as much of the answer as fits. An app draws it in
    /// a button that opens the answer in full, at which point this line drops
    /// the preview, turns the chevron down, and reads at the chat's own size
    /// with no one-line limit.
    public struct ChatExchangeRow: View {
        public var name: String
        /// The asker's name color; nil reads secondary.
        public var nameColor: Color?
        public var command: String
        /// The newest answer, nil while the bot hasn't said anything yet.
        public var answer: String?
        public var open: Bool
        public init(name: String, nameColor: Color? = nil, command: String, answer: String?, open: Bool) {
            (self.name, self.nameColor, self.command, self.answer, self.open) = (name, nameColor, command, answer, open)
        }
        public var body: some View {
            HStack(alignment: .firstTextBaseline, spacing: 4) {
                Image(systemName: open ? "chevron.down" : "chevron.right")
                    .font(.caption2.bold())
                    .foregroundStyle(.tertiary)
                    .opacity(answer == nil ? 0 : 1)
                    .accessibilityHidden(true)
                Text(name).foregroundStyle(nameColor ?? .secondary)
                Text(command).monospaced().foregroundStyle(.secondary)
                if !open, let answer {
                    Text("→ \(answer)").foregroundStyle(.tertiary)
                }
            }
            // Folded, the row is a quiet one-liner; open, it reads at the chat's
            // own size, like the bot's answer drawn under it.
            .font(open ? nil : .caption)
            .lineLimit(open ? nil : 1)
            .accessibilityElement(children: .combine)
        }
    }

    /// Badge chips borrow the roles' usual colors; a badge the app has no
    /// opinion about gets the neutral chip.
    public func badgeColor(_ chip: String) -> Color {
        if chip == "mod" { return .green }
        if chip.hasPrefix("sub") { return .purple }
        return .secondary
    }

    /// A `#rrggbb` string as a `Color`.
    public func hexColor(_ hex: String) -> Color {
        let v = UInt64(hex.dropFirst(), radix: 16) ?? 0
        return Color(
            .sRGB,
            red: Double((v >> 16) & 0xff) / 255,
            green: Double((v >> 8) & 0xff) / 255,
            blue: Double(v & 0xff) / 255
        )
    }

    /// Emote art for an id. A third-party emote (BTTV, 7TV, FFZ, from the
    /// console's table) is named by its whole image URL, used as-is; anything
    /// else is a Twitch id, whose 2.0 dark asset suits the chat log. Both are
    /// 2x art, which lands at about a line of text drawn at 2x.
    public func emoteURL(_ id: String) -> URL? {
        if id.hasPrefix("https://") { return URL(string: id) }
        return URL(string: "https://static-cdn.jtvnw.net/emoticons/v2/\(id)/default/dark/2.0")
    }

    /// Art off the network at a known scale — the chat log's emotes and its
    /// badges are both CDN assets drawn inline at about a line of text.
    public func remoteImage(_ url: URL, scale: CGFloat) async -> Image? {
        guard let (data, _) = try? await URLSession.shared.data(from: url) else { return nil }
        #if os(macOS)
            guard let art = NSImage(data: data) else { return nil }
            art.size = NSSize(width: art.size.width / scale, height: art.size.height / scale)
            return Image(nsImage: art)
        #else
            guard let art = UIImage(data: data, scale: scale) else { return nil }
            return Image(uiImage: art)
        #endif
    }

    /// The timeout lengths the menu offers, Chatterino's short list.
    private let timeouts = [60, 600, 3600, 86400]

    /// A timeout's length as a mod reads it: `10 minutes`, `1 hour`.
    public func timeoutLength(_ seconds: Int) -> String {
        Duration.seconds(seconds).formatted(.units(allowed: [.hours, .minutes], width: .wide))
    }

    /// What a warning says when the mod typed nothing: Twitch insists on a
    /// reason, and the viewer has to read one to chat again.
    public var defaultWarning: String { String(localized: "Please keep to the chat rules", bundle: .module) }

    /// A chat line's context menu: Translate for a line with words to read,
    /// then the moderation verbs a nil closure leaves out. `ban` takes the
    /// seconds, 0 for good, and the reason the mod typed, nil for none: a
    /// length from the submenu is one tap with no reason, the submenu's last
    /// item and the ban itself ask in an alert, where the reason is optional.
    /// The ban always asks first, the one verb that doesn't undo itself.
    /// `warn` takes the reason, asked for in an alert. Delete comes first: it
    /// answers what was said rather than who said it. `hide` and `report` are
    /// the viewer's verbs: hide keeps this chatter's lines off this device,
    /// report opens their Twitch page, where Twitch's own report form lives.
    /// tvOS has no context menus, so there it draws the line bare.
    public struct ChatLineMenu: ViewModifier {
        var translatable: String?
        var name: String
        var delete: (() -> Void)?
        var ban: ((Int, String?) -> Void)?
        var reply: (() -> Void)?
        var warn: ((String) -> Void)?
        var hide: (() -> Void)?
        var report: URL?
        var profile: (() -> Void)?
        @Environment(\.openURL) private var openURL
        /// Whether the system translation sheet is up for this line.
        @State private var translating = false
        @State private var banning = false
        @State private var timingOut = false
        @State private var warning = false
        @State private var reason = ""

        /// `translatable` is the text the Translate item offers, nil for none;
        /// `name` is who the ban confirmation names; `profile`, when given,
        /// heads the menu as the way to the chatter's card, then `reply`.
        public init(
            translatable: String?, name: String, delete: (() -> Void)?, ban: ((Int, String?) -> Void)?,
            reply: (() -> Void)? = nil, warn: ((String) -> Void)? = nil,
            hide: (() -> Void)? = nil, report: URL? = nil, profile: (() -> Void)? = nil
        ) {
            self.translatable = translatable
            self.name = name
            self.delete = delete
            self.ban = ban
            self.reply = reply
            self.warn = warn
            self.hide = hide
            self.report = report
            self.profile = profile
        }

        /// The typed reason, nil when the field was left blank.
        private var why: String? { reason.isEmpty ? nil : reason }

        public func body(content: Content) -> some View {
            // The TV has no pointer for a menu and the watch no room for one.
            #if os(tvOS) || os(watchOS)
                content
            #else
                // Viewers chat in several languages. The system sheet translates
                // on device, picking the source language itself, and asks to
                // download a language pack the first time it meets one.
                // ponytail: the sheet is the ceiling — a TranslationSession
                // rendering every line inline is the upgrade if reading one at a
                // time palls.
                content
                    .contextMenu {
                        if let profile {
                            Button(String(localized: "View profile", bundle: .module), systemImage: "person.crop.circle", action: profile)
                        }
                        if let reply {
                            Button(String(localized: "Reply", bundle: .module), systemImage: "arrowshape.turn.up.left", action: reply)
                        }
                        #if canImport(Translation)
                            if translatable != nil {
                                Button(String(localized: "Translate", bundle: .module), systemImage: "translate") { translating = true }
                            }
                        #endif
                        if let hide {
                            Button(String(localized: "Hide messages from \(name)", bundle: .module), systemImage: "eye.slash", action: hide)
                        }
                        if let report {
                            Button(String(localized: "Report on Twitch", bundle: .module), systemImage: "flag") { openURL(report) }
                        }
                        if let delete {
                            Button(String(localized: "Delete message", bundle: .module), systemImage: "trash", role: .destructive, action: delete)
                        }
                        if warn != nil {
                            Button(String(localized: "Warn", bundle: .module), systemImage: "exclamationmark.bubble") { warning = true }
                        }
                        if let ban {
                            Menu(String(localized: "Time out", bundle: .module), systemImage: "clock.badge.xmark") {
                                ForEach(timeouts, id: \.self) { seconds in
                                    Button(timeoutLength(seconds)) { ban(seconds, nil) }
                                }
                                Divider()
                                Button(String(localized: "With a reason…", bundle: .module), systemImage: "text.bubble") {
                                    reason = ""
                                    timingOut = true
                                }
                            }
                            Button(String(localized: "Ban", bundle: .module), systemImage: "nosign", role: .destructive) {
                                reason = ""
                                banning = true
                            }
                        }
                    }
                    .alert(String(localized: "Ban \(name) from the channel?", bundle: .module), isPresented: $banning) {
                        TextField(String(localized: "Reason (optional)", bundle: .module), text: $reason)
                        Button(String(localized: "Ban", bundle: .module), role: .destructive) { ban?(0, why) }
                        Button(String(localized: "Cancel", bundle: .module), role: .cancel) {}
                    } message: {
                        Text("Other mods see the reason, and so do they.", bundle: .module)
                    }
                    .alert(String(localized: "Time out \(name)", bundle: .module), isPresented: $timingOut) {
                        TextField(String(localized: "Reason (optional)", bundle: .module), text: $reason)
                        ForEach(timeouts, id: \.self) { seconds in
                            Button(timeoutLength(seconds)) { ban?(seconds, why) }
                        }
                        Button(String(localized: "Cancel", bundle: .module), role: .cancel) {}
                    }
                    .alert(String(localized: "Warn \(name)", bundle: .module), isPresented: $warning) {
                        TextField(String(localized: "Reason", bundle: .module), text: $reason)
                        Button(String(localized: "Warn", bundle: .module)) { warn?(reason.isEmpty ? defaultWarning : reason) }
                        Button(String(localized: "Cancel", bundle: .module), role: .cancel) {}
                    } message: {
                        Text("They can't chat again until they've read it.", bundle: .module)
                    }
                    #if canImport(Translation)
                        .translationPresentation(isPresented: $translating, text: translatable ?? "")
                    #endif
            #endif
        }
    }

    /// A chatter's card, from a tap on their line, in the order every card
    /// of theirs shares: who they are, what the app knows of them, what they
    /// have said in this session, the app's own content, then the way out to
    /// Twitch. `recent` is their lines' text from the log, oldest first — the
    /// ring, not an API, so it is only what this device saw. `load` reads the
    /// profile; until it answers, or if it fails, the card shows the name it
    /// was opened with. `details` reads what the app knows of the chatter
    /// beyond Twitch — its own stats, say — drawn as label/value rows.
    ///
    /// `badges` are short tags beside the name (a star, "bot") and
    /// `subtitles` are lines under it (a former name). A change to `reread`
    /// reads `details` again and leaves the profile and avatar alone.
    /// `extras` is the app's own content — its actions, say — drawn above the
    /// footer. tvOS draws no way out to Twitch.
    public struct UserCard<Extras: View>: View {
        var displayName: String
        var login: String
        var badges: [String]
        var subtitles: [String]
        var recent: [String]
        var reread: Int
        var load: () async -> TwitchUser?
        var details: () async -> [UserFact]
        var extras: Extras
        @State private var user: TwitchUser?
        @State private var avatar: Image?
        @State private var facts: [UserFact] = []

        public init(
            displayName: String, login: String, badges: [String] = [], subtitles: [String] = [], recent: [String],
            reread: Int = 0, load: @escaping () async -> TwitchUser?,
            details: @escaping () async -> [UserFact] = { [] }, @ViewBuilder extras: () -> Extras
        ) {
            self.displayName = displayName
            self.login = login
            self.badges = badges
            self.subtitles = subtitles
            self.recent = recent
            self.reread = reread
            self.load = load
            self.details = details
            self.extras = extras()
        }

        public var body: some View {
            VStack(alignment: .leading, spacing: 16) {
                HStack(spacing: 12) {
                    (avatar ?? Image(systemName: "person.crop.circle.fill"))
                        .resizable()
                        .scaledToFill()
                        .foregroundStyle(.secondary)
                        .frame(width: 56, height: 56)
                        .clipShape(Circle())
                        .accessibilityHidden(true)
                    VStack(alignment: .leading, spacing: 2) {
                        HStack(spacing: 6) {
                            Text(user?.displayName ?? displayName).font(.headline)
                            ForEach(badges, id: \.self) { badge in
                                Text(badge)
                                    .font(.caption2.bold())
                                    .padding(.horizontal, 6)
                                    .padding(.vertical, 2)
                                    .background(.quaternary, in: .capsule)
                            }
                        }
                        Group {
                            if let user {
                                Text("On Twitch since \(user.createdAt.formatted(.dateTime.month(.wide).year()))", bundle: .module)
                            }
                            ForEach(subtitles, id: \.self) { Text($0) }
                        }
                        .font(.caption)
                        .foregroundStyle(.secondary)
                    }
                }
                if !facts.isEmpty {
                    Grid(alignment: .leading, horizontalSpacing: 12, verticalSpacing: 4) {
                        ForEach(facts) { fact in
                            GridRow {
                                Text(fact.label).foregroundStyle(.secondary)
                                Text(fact.value).monospacedDigit()
                            }
                        }
                    }
                    .font(.subheadline)
                }
                if !recent.isEmpty {
                    VStack(alignment: .leading, spacing: 6) {
                        Text("Recent messages", bundle: .module).font(.caption.bold()).foregroundStyle(.secondary)
                        // ponytail: the last five; a scrolling list if a
                        // chatty viewer's card needs the whole session.
                        ForEach(Array(recent.suffix(5).enumerated()), id: \.offset) { _, text in
                            Text(text).font(.subheadline).lineLimit(3)
                        }
                    }
                }
                extras
                // tvOS has no browser to hand the link to.
                #if !os(tvOS)
                    if let url = URL(string: "https://www.twitch.tv/\(login)") {
                        Link(destination: url) {
                            Label(String(localized: "Open \(displayName) on Twitch", bundle: .module), systemImage: "arrow.up.right.square")
                        }
                        .font(.subheadline)
                    }
                #endif
            }
            .padding()
            .frame(maxWidth: .infinity, alignment: .leading)
            .task {
                user = await load()
                if let url = user?.profileImage { avatar = await remoteImage(url, scale: 1) }
            }
            .task(id: reread) { facts = await details() }
        }
    }

    extension UserCard where Extras == EmptyView {
        /// A card with nothing of the app's own above the footer.
        public init(
            displayName: String, login: String, badges: [String] = [], subtitles: [String] = [], recent: [String],
            reread: Int = 0, load: @escaping () async -> TwitchUser?,
            details: @escaping () async -> [UserFact] = { [] }
        ) {
            self.init(
                displayName: displayName, login: login, badges: badges, subtitles: subtitles, recent: recent,
                reread: reread, load: load, details: details
            ) { EmptyView() }
        }
    }
#endif
