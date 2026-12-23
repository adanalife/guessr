import GuessrKit
import Nuke
import NukeUI
import SwiftUI

/// The channel's chat, under the Watch tab's player: the signed-in login's,
/// or read anonymously while signed out.
struct ChatPane: View {
    @Environment(Account.self) private var account

    var body: some View {
        if let session = account.session {
            let mayModerate = account.isMod && session.canModerate
            let lines = (account.chat?.lines ?? []).filter { account.hiddenChatters[$0.userId] == nil }
            ChatLog(lines: mayModerate ? lines : lines.filter { !$0.deleted }, mayModerate: mayModerate)
                .task(id: session.userID) { await account.openChat() }
                // The lines, not their count: a full ring and a mod's
                // delete both change what's saved and leave the count be.
                .onChange(of: lines) { Saved.chat = lines }
        } else {
            ChatLog(
                lines: (account.lurk?.lines ?? []).filter { !$0.deleted && account.hiddenChatters[$0.userId] == nil },
                mayModerate: false
            )
            .task { account.openLurk() }
        }
    }
}

/// The log and the composer. Lines come in as a value so a preview can draw
/// them without a live chat; sending and moderating go through the account's.
struct ChatLog: View {
    @Environment(Account.self) private var account
    var lines: [ChatLine]
    var mayModerate: Bool
    @State private var text = ""
    /// Whether the log tracks the newest line. Only a gesture turns it off —
    /// content growing under a reader who hasn't moved keeps them following.
    @State private var following = true
    @State private var hasNew = false
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    /// The last send or moderation Twitch refused, until the next one.
    @State private var error: String?
    /// The last timeout or ban this mod made, offered back as an undo — a
    /// long-press menu on a phone is easy to mis-tap.
    @State private var banned: Banned?
    /// Whether the composer holds the keyboard. The log sits behind the
    /// keyboard while it does, so there has to be a way to give it back.
    @FocusState private var composing: Bool
    /// The channel's emotes and Twitch's, for the picker; empty until read.
    @State private var emotes: [ChatEmote] = []
    @State private var pickingEmote = false
    /// The line the next send answers, from its long-press Reply.
    @State private var replyingTo: ChatLine?
    /// Commands whose bot answers are drawn in full rather than folded.
    @State private var openCommands: Set<String> = []
    /// When this viewer's last message went, which slow mode counts from.
    @State private var lastSent: Date?
    /// Whether slow mode is still holding the next send back.
    @State private var cooling = false
    @AppStorage(GuessrApp.openTabKey) private var openTab = ""

    var body: some View {
        VStack(spacing: 0) {
            log
            if let banned { undoBar(banned) }
            if let status = error ?? connectionStatus {
                Text(status)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                    .frame(maxWidth: .infinity)
                    .padding(.horizontal)
                    // Clear of the composer, so it reads as the log's state
                    // rather than a label on the text field.
                    .padding(.vertical, 8)
            }
            if let stub = mentionInProgress(text) { mentions(matching: stub) }
            if mayModerate, let held = account.chat?.held, !held.isEmpty { heldBar(held) }
            if let mode = account.chat?.mode, let summary = mode.summary { modeBar(mode, summary) }
            if let replyingTo { replyBar(replyingTo) }
            if account.session == nil { signInBar } else { composer }
            if pickingEmote { emotePicker }
        }
        .toolbar {
            // A short log has nothing to drag, so the drag-to-dismiss needs a
            // button beside it.
            ToolbarItem(placement: .keyboard) {
                Button("Done") { composing = false }
            }
        }
        // Keyed on the chat, which arrives after the first appearance.
        .task(id: account.chat.map(ObjectIdentifier.init)) { await loadArt() }
        .task(id: lastSent) { await coolDown() }
    }

    /// AutoMod's queue: each held message with its reason and the two
    /// verdicts. Twitch tells every mod's client when one rules, so a row
    /// leaves on its own.
    private func heldBar(_ held: [HeldMessage]) -> some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 6) {
                ForEach(held) { message in
                    HStack(alignment: .firstTextBaseline) {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(verbatim: "\(message.displayName): \(message.text)").font(.subheadline).lineLimit(3)
                            Text(message.why).font(.caption).foregroundStyle(.secondary)
                        }
                        Spacer()
                        Button("Allow", systemImage: "checkmark") { rule(message, allow: true) }
                        Button("Deny", systemImage: "xmark") { rule(message, allow: false) }
                    }
                    .labelStyle(.iconOnly)
                    .buttonStyle(.bordered)
                }
            }
            .padding(.horizontal)
        }
        // ponytail: three rows tall; AutoMod rarely holds more at once.
        .frame(maxHeight: 150)
        .background(.orange.opacity(0.12))
    }

    private func rule(_ message: HeldMessage, allow: Bool) {
        guard let chat = account.chat else { return }
        Task {
            await account.refreshIfNeeded()
            do {
                try await chat.helix.rule(messageId: message.id, allow: allow)
                error = nil
            } catch {
                self.error = error.localizedDescription
            }
        }
    }

    /// Flips one of the channel's modes. The bar updates when Twitch echoes
    /// the change over EventSub, not before.
    private func setMode(_ change: (inout ChatMode) -> Void) {
        guard let chat = account.chat else { return }
        var mode = chat.mode
        change(&mode)
        Task {
            await account.refreshIfNeeded()
            do {
                try await chat.helix.update(mode: mode)
                error = nil
            } catch {
                self.error = error.localizedDescription
            }
        }
    }

    /// The modes a mod can switch. Slow mode and followers-only take Twitch's
    /// defaults, 30 seconds and any follower.
    // ponytail: fixed lengths; a picker per mode if a mod ever asks for 2m.
    private var modeMenu: some View {
        let mode = account.chat?.mode ?? ChatMode()
        return Menu {
            Toggle("Slow mode", isOn: Binding(get: { mode.slowSeconds > 0 }, set: { on in setMode { $0.slowSeconds = on ? 30 : 0 } }))
            Toggle(
                "Followers only",
                isOn: Binding(get: { mode.followerMinutes != nil }, set: { on in setMode { $0.followerMinutes = on ? 0 : nil } }))
            Toggle("Subscribers only", isOn: Binding(get: { mode.subscribersOnly }, set: { on in setMode { $0.subscribersOnly = on } }))
            Toggle("Emotes only", isOn: Binding(get: { mode.emoteOnly }, set: { on in setMode { $0.emoteOnly = on } }))
            Toggle("Unique messages", isOn: Binding(get: { mode.uniqueOnly }, set: { on in setMode { $0.uniqueOnly = on } }))
        } label: {
            Image(systemName: mode.summary == nil ? "lock.open" : "lock.fill")
        }
        .accessibilityLabel("Chat modes")
        .disabled(account.chat == nil)
    }

    /// A mod is held to none of the modes, so sees them without a countdown.
    private func modeBar(_ mode: ChatMode, _ summary: String) -> some View {
        TimelineView(.periodic(from: .now, by: 1)) { context in
            let wait = account.isMod ? 0 : mode.wait(since: lastSent, now: context.date)
            Label(
                wait > 0 ? String(localized: "\(summary) · wait \(wait)s") : summary,
                systemImage: mode.slowSeconds > 0 ? "hourglass" : "lock")
        }
        .font(.caption)
        .foregroundStyle(.secondary)
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal)
    }

    /// Holds the send button through slow mode's wait, which Twitch would
    /// otherwise answer by dropping the message.
    private func coolDown() async {
        guard let chat = account.chat, !account.isMod else { return }
        let wait = chat.mode.wait(since: lastSent)
        guard wait > 0 else { return }
        cooling = true
        try? await Task.sleep(for: .seconds(wait))
        cooling = false
    }

    /// A socket error means nothing to a player, and the chat retries on its
    /// own, so while it is down the log says only that it is on its way. An
    /// empty log says so itself, in its middle.
    private var connectionStatus: String? {
        guard account.chat != nil || account.lurk != nil else { return nil }
        return connected ? account.chat?.lastError : lines.isEmpty ? nil : String(localized: "Connecting…")
    }

    private var connected: Bool { account.chat?.isConnected ?? account.lurk?.isConnected ?? false }

    /// Where the composer goes for a viewer reading anonymously: the way to
    /// Settings' Twitch login, in a build that has one.
    @ViewBuilder private var signInBar: some View {
        if account.auth.isConfigured {
            Button("Sign in with Twitch to chat", systemImage: "person.crop.circle") { openTab = "Settings" }
                .frame(maxWidth: .infinity)
                .padding()
                .background(.bar)
        }
    }

    private func loadArt() async {
        guard let chat = account.chat else { return }
        await BadgeArt.shared.load { try await chat.helix.badgeArt() }
        if emotes.isEmpty { emotes = (try? await chat.helix.emotes()) ?? [] }
    }

    /// The last line kept from last time, which the rule sits under.
    private var earlierEnd: String? { lines.last { account.earlierChat.contains($0.id) }?.id }

    /// Who has spoken, newest first, once each.
    private var chatters: [ChatLine] {
        var seen: Set<String> = []
        return lines.reversed().filter { seen.insert($0.login).inserted }
    }

    /// The chatters whose name starts with what has been typed after the `@`;
    /// a tap finishes the word.
    private func mentions(matching stub: String) -> some View {
        let needle = stub.lowercased()
        let hits = chatters.filter {
            $0.login.hasPrefix(needle) || $0.displayName.lowercased().hasPrefix(needle)
        }.prefix(8)
        return ScrollView(.horizontal) {
            HStack {
                ForEach(hits) { line in
                    Button("@\(line.displayName)") { text = completingLastWord(text, with: "@\(line.displayName)") }
                        .buttonStyle(.bordered)
                        .font(.caption)
                }
            }
            .padding(.horizontal)
        }
        .scrollIndicators(.hidden)
    }

    /// The emotes as a grid of their art; a tap types the name.
    private var emotePicker: some View {
        ScrollView {
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 36))], spacing: 8) {
                ForEach(emotes) { emote in
                    Button {
                        let head = text.isEmpty || text.hasSuffix(" ") ? text : text + " "
                        text = head + emote.name + " "
                    } label: {
                        LazyImage(request: EmoteArt.request(emote.id)) { state in
                            if let image = state.image {
                                image.resizable().scaledToFit()
                            } else {
                                Text(emote.name).font(.caption2).lineLimit(1).minimumScaleFactor(0.5)
                            }
                        }
                        .frame(width: 32, height: 32)
                    }
                    .accessibilityLabel(emote.name)
                }
            }
            .padding()
        }
        .frame(height: 180)
        .background(.thinMaterial)
    }

    private var log: some View {
        ScrollViewReader { proxy in
            List(lines.threaded(open: openCommands)) { row in
                let line = row.line
                ChatLineView(
                    line: line, nested: row.nested, exchange: exchange(row), mayModerate: mayModerate, error: $error,
                    banned: $banned,
                    // A chatter's history is for the channel's staff; a
                    // viewer's card, or the owner's look as one, has none.
                    recent: {
                        guard account.seesBoards else { return [] }
                        return lines.filter { $0.userId == line.userId && !$0.text.isEmpty }.map(\.text)
                    }
                ) {
                    reply(to: line)
                }
                    .listRowSeparator(.hidden)
                    // Last time's lines read dimmed, under a rule that marks
                    // where this session starts.
                    .opacity(account.earlierChat.contains(line.id) ? 0.55 : 1)
                if line.id == earlierEnd {
                    Label("Earlier, from your last visit", systemImage: "clock.arrow.circlepath")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity)
                        .listRowSeparator(.hidden)
                }
            }
            .listStyle(.plain)
            // A quiet channel and one still connecting would otherwise both
            // be a blank page.
            .overlay {
                if lines.isEmpty {
                    Text(
                        connected
                            ? "Connected · nobody has said anything yet"
                            : "Connecting…"
                    )
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                    .padding()
                }
            }
            .defaultScrollAnchor(.bottom)
            .scrollDismissesKeyboard(.interactively)
            .onScrollPhaseChange { _, phase, context in
                guard phase == .interacting || phase == .idle else { return }
                following = atBottom(context.geometry)
                if following { hasNew = false }
            }
            // The newest id rather than the count: a full ring stays the same
            // length as lines arrive.
            .onChange(of: lines.last?.id) {
                if following { scroll(proxy) } else { hasNew = true }
            }
            .safeAreaInset(edge: .bottom) {
                // An inset rather than an overlay, so the pill never sits on
                // top of the newest line it is announcing. Any reader scrolled
                // up gets it, new lines or not, as the way back down.
                if hasNew || !following {
                    Button {
                        scroll(proxy)
                        following = true
                        hasNew = false
                    } label: {
                        Label(hasNew ? "new" : "latest", systemImage: "arrow.down")
                            .font(.caption.bold())
                            .padding(.horizontal, 12)
                            .padding(.vertical, 6)
                            .background(.thinMaterial, in: Capsule())
                    }
                    .buttonStyle(.plain)
                    .padding(.bottom, 4)
                    // Up off the composer it sits on, and back down into it.
                    .transition(reduceMotion ? AnyTransition.opacity : .move(edge: .bottom).combined(with: .opacity))
                }
            }
            .animation(.smooth, value: hasNew || !following)
        }
    }

    private func undoBar(_ ban: Banned) -> some View {
        HStack {
            Text(ban.summary)
            Spacer()
            Button("Undo") { unban(ban) }
            Button("Dismiss", systemImage: "xmark") { banned = nil }
                .labelStyle(.iconOnly)
        }
        .font(.caption)
        .padding(.horizontal)
        .padding(.vertical, 4)
    }

    private func unban(_ ban: Banned) {
        guard let chat = account.chat else { return }
        banned = nil
        Task {
            await account.refreshIfNeeded()
            do {
                try await chat.helix.unban(userId: ban.userId)
                error = nil
            } catch {
                self.error = error.localizedDescription
            }
        }
    }

    /// Threads the next send under `line`, and starts it with the `@name`
    /// every other client shows a reply with.
    private func reply(to line: ChatLine) {
        replyingTo = line
        let at = "@\(line.displayName)"
        if !text.hasPrefix(at) { text = at + " " + text }
        composing = true
    }

    private func replyBar(_ line: ChatLine) -> some View {
        HStack {
            Label("Replying to \(line.displayName)", systemImage: "arrowshape.turn.up.left")
                .lineLimit(1)
            Spacer()
            Button("Cancel reply", systemImage: "xmark") { replyingTo = nil }
                .labelStyle(.iconOnly)
        }
        .font(.caption)
        .foregroundStyle(.secondary)
        .padding(.horizontal)
    }

    private func atBottom(_ geo: ScrollGeometry) -> Bool {
        geo.contentOffset.y + geo.containerSize.height
            >= geo.contentSize.height + geo.contentInsets.bottom - 40
    }

    /// A viewer's command, drawn as one line with the bot's answer folded in.
    private func exchange(_ row: ThreadedLine<ChatLine>) -> ChatLineView.Exchange? {
        guard !row.nested, isChatCommand(row.line.text), !isChatBot(row.line.login) else { return nil }
        let id = row.line.id
        return .init(answer: row.answers.last?.text, open: openCommands.contains(id)) {
            if openCommands.remove(id) == nil { openCommands.insert(id) }
        }
    }

    private func scroll(_ proxy: ScrollViewProxy) {
        // The last line drawn, which a reply nested up the log is not.
        guard let last = lines.threaded(open: openCommands).last?.id else { return }
        withAnimation { proxy.scrollTo(last, anchor: .bottom) }
    }

    private var composer: some View {
        HStack {
            if mayModerate { modeMenu }
            Button { pickingEmote.toggle() } label: { Image(systemName: pickingEmote ? "keyboard" : "face.smiling") }
                .accessibilityLabel(pickingEmote ? "Hide emotes" : "Emotes")
                .disabled(emotes.isEmpty)
            TextField("Say something as \(account.session?.login ?? String(localized: "you"))", text: $text)
                .textFieldStyle(.plain)
                .padding(.horizontal, 12)
                .padding(.vertical, 8)
                .background(.thinMaterial, in: Capsule())
                .focused($composing)
                .onSubmit(send)
            Button(action: send) { Image(systemName: "paperplane.fill") }
                .accessibilityLabel("Send")
                .disabled(account.chat == nil || cooling || text.trimmingCharacters(in: .whitespaces).isEmpty)
        }
        .padding()
        .background(.bar)
    }

    private func send() {
        let msg = text.trimmingCharacters(in: .whitespaces)
        guard !msg.isEmpty, !cooling, let chat = account.chat else { return }
        let parent = replyingTo?.id
        text = ""
        pickingEmote = false
        replyingTo = nil
        Task {
            await account.refreshIfNeeded()
            do {
                try await chat.helix.send(msg, replyTo: parent)
                lastSent = .now
                error = nil
            } catch {
                self.error = error.localizedDescription
            }
        }
    }
}

struct ChatLineView: View {
    @Environment(Account.self) private var account
    var line: ChatLine
    /// Drawn under the line it answers, which then needs no quote.
    var nested = false
    /// A command and its folded answer: a quiet line a tap opens.
    struct Exchange {
        var answer: String?
        var open: Bool
        var toggle: () -> Void
    }
    var exchange: Exchange?
    var mayModerate: Bool
    @Binding var error: String?
    @Binding var banned: Banned?
    /// The chatter's lines in this log, read when their card opens; empty
    /// for a login that isn't staff.
    var recent: () -> [String]
    /// Starts a reply to this line in the composer.
    var reply: () -> Void
    @State private var showingCard = false
    /// Emote art fetched since this line first drew, by the id Twitch named
    /// it with. Art already in `EmoteArt`'s cache never lands here.
    @State private var emotes: [String: CGImage] = [:]

    var body: some View {
        // A button, so the row highlights under the finger, a slide off it
        // cancels, and VoiceOver says it opens something.
        Button { if let exchange { exchange.toggle() } else { showingCard = true } } label: {
            if let exchange {
                ChatExchangeRow(
                    name: line.displayName, nameColor: line.colorHex.map(hexColor), command: line.text,
                    answer: exchange.answer, open: exchange.open)
                    .contentShape(Rectangle())
            } else {
                row
            }
        }
            .foregroundStyle(.primary)
            .listRowBackground(tint)
            .sheet(isPresented: $showingCard) {
                UserCard(displayName: line.displayName, login: line.login, recent: recent()) {
                    try? await account.chat?.helix.user(id: line.userId)
                }
                .presentationDetents([.medium])
            }
            .modifier(
                ChatLineMenu(
                    translatable: line.text.isEmpty ? nil : line.text,
                    name: line.displayName,
                    delete: mayModerate && !line.deleted ? { moderate { try await $0.delete(messageId: line.id) } } : nil,
                    ban: mayModerate
                        ? { seconds, reason in
                            moderate {
                                try await $0.ban(userId: line.userId, seconds: seconds, reason: reason)
                                banned = Banned(userId: line.userId, name: line.displayName, seconds: seconds)
                            }
                        } : nil,
                    reply: account.session != nil && line.kind == nil && !line.deleted ? reply : nil,
                    warn: mayModerate && !line.isBroadcaster
                        ? { reason in moderate { try await $0.warn(userId: line.userId, reason: reason) } } : nil,
                    // Not on your own lines: there is nobody to hide or report.
                    hide: line.userId == account.session?.userID ? nil : { account.hiddenChatters[line.userId] = line.displayName },
                    report: line.userId == account.session?.userID ? nil : URL(string: "https://www.twitch.tv/\(line.login)")))
    }

    private var row: some View {
        HStack(alignment: .firstTextBaseline, spacing: 6) {
            VStack(alignment: .leading, spacing: 2) {
                // A sub, gift, raid or announcement: Twitch's sentence about
                // it, then anything the chatter said as an ordinary line.
                if let kind = line.kind, let notice = line.notice {
                    Label(notice, systemImage: kindSymbol(kind))
                        .font(.caption.italic())
                        .foregroundStyle(.secondary)
                }
                if let parent = line.reply, !nested {
                    Label("\(parent.displayName): \(parent.text)", systemImage: "arrow.turn.down.right")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                }
                if line.isFirstMessage {
                    Label("First message in the channel", systemImage: "hand.wave.fill")
                        .font(.caption.italic())
                        .foregroundStyle(.secondary)
                }
                if line.kind == nil || !line.text.isEmpty {
                    HStack(alignment: .firstTextBaseline, spacing: 4) {
                        ForEach(line.badgeTags) { BadgeMark(tag: $0) }
                        Text("\(username): \(words)")
                            .font(.subheadline)
                            // What a mod sees of a removed line: struck, not gone.
                            .strikethrough(line.deleted)
                            .opacity(line.deleted ? 0.5 : 1)
                    }
                }
            }
            .task(id: line.id) { await loadEmotes() }
            .padding(.leading, nested ? 20 : 0)
            .overlay(alignment: .topLeading) {
                if nested {
                    Image(systemName: "arrow.turn.down.right")
                        .font(.caption)
                        .foregroundStyle(.tertiary)
                        .accessibilityHidden(true)
                }
            }
            Spacer(minLength: 4)
            Text(shortAge(line.timestamp))
                .font(.caption.monospaced())
                .foregroundStyle(.tertiary)
        }
        .contentShape(Rectangle())
    }

    /// Runs a moderation verb on a fresh token. Twitch checks the mod's
    /// standing again, and says so when it refuses.
    private func moderate(_ verb: @escaping (Helix) async throws -> Void) {
        guard let chat = account.chat else { return }
        Task {
            await account.refreshIfNeeded()
            do {
                try await verb(chat.helix)
                error = nil
            } catch {
                self.error = error.localizedDescription
            }
        }
    }

    /// A line worth a second look reads on a wash: one that names the reader,
    /// a first-timer to welcome, or one bought with channel points.
    private var tint: Color? {
        if let me = account.session?.login, line.mentions(me) { return .accentColor.opacity(0.18) }
        if line.isFirstMessage { return .green.opacity(0.12) }
        if line.isPointsHighlight { return .purple.opacity(0.18) }
        return nil
    }

    /// The sender's name in their Twitch color, or the palette's for one who
    /// never picked. A bot reads muted.
    private var username: Text {
        Text(line.displayName).bold().foregroundStyle(line.colorHex.map(hexColor) ?? .secondary)
    }

    /// The words, with any emote whose art has arrived drawn in place of its
    /// name, and read aloud as that name. Until then — and if the fetch fails —
    /// the name shows, which is what the chatter typed.
    private var words: Text {
        line.fragments.reduce(Text("")) { text, fragment in
            if case .emote(let id, _) = fragment, let art = emotes[id] ?? EmoteArt.cached(id) {
                // The 2.0 asset at 2x lands at about a line of text.
                return Text("\(text)\(Image(art, scale: 2, label: Text(fragment.text)))")
            }
            return Text("\(text)\(fragment.text)")
        }
    }

    private func loadEmotes() async {
        for case .emote(let id, _) in line.fragments where emotes[id] == nil && EmoteArt.cached(id) == nil {
            if let art = await EmoteArt.load(id) { emotes[id] = art }
        }
    }
}

/// Emote art through Nuke's shared pipeline: fetched and decoded once per
/// launch and shared by every line and the picker, so a popular emote is a
/// memory hit — drawn on a line's first frame — rather than a fetch and decode
/// each time its row scrolls back into view.
enum EmoteArt {
    static func request(_ id: String) -> ImageRequest { ImageRequest(url: emoteURL(id)) }

    /// The art if it is already decoded in memory, without waiting.
    static func cached(_ id: String) -> CGImage? { ImagePipeline.shared.cache[request(id)]?.image.cgImage }

    // ponytail: the first frame — an animated emote's GIF holds still, because
    // art inlined in a `Text` can't animate. Playing it means drawing the line
    // as a flow of views rather than one wrapping `Text`.
    static func load(_ id: String) async -> CGImage? {
        try? await ImagePipeline.shared.image(for: request(id)).cgImage
    }
}

/// A timeout or ban, as the undo bar names it.
struct Banned {
    var userId: String
    var name: String
    /// 0 for a ban.
    var seconds: Int

    var summary: String {
        guard seconds > 0 else { return String(localized: "Banned \(name)") }
        return String(localized: "Timed out \(name) for \(timeoutLength(seconds))")
    }
}

/// The glyph for a notice's `notice_type`; a shared-chat variant reads as its
/// plain kind.
private func kindSymbol(_ kind: String) -> String {
    switch kind.replacingOccurrences(of: "shared_chat_", with: "") {
    case "sub", "resub", "prime_paid_upgrade": "star.fill"
    case "sub_gift", "community_sub_gift", "gift_paid_upgrade", "pay_it_forward": "gift.fill"
    case "raid", "unraid": "person.2.fill"
    case "announcement": "megaphone.fill"
    default: "sparkles"
    }
}

/// How long ago, in its coarsest unit — `12s`, `45m`, `2h`, `3d`.
// ponytail: drawn when the line is, so it ages only as new lines redraw the
// log; a TimelineView if a quiet chat's ages need to tick.
private func shortAge(_ then: Date, now: Date = .now) -> String {
    let s = max(Int(now.timeIntervalSince(then)), 0)
    switch s {
    case ..<60: return String(localized: "\(s)s")
    case ..<3600: return String(localized: "\(s / 60)m")
    case ..<86400: return String(localized: "\(s / 3600)h")
    default: return String(localized: "\(s / 86400)d")
    }
}

#Preview {
    let now = Date.now
    NavigationStack {
        ChatLog(
            lines: [
                ChatLine(
                    id: "1", userId: "10", login: "mathgaming", displayName: "mathgaming", text: "morning from the van",
                    badges: ["moderator": "1", "subscriber": "3012"], timestamp: now.addingTimeInterval(-300)),
                ChatLine(
                    id: "2", userId: "11", login: "roadwatcher", displayName: "RoadWatcher", text: "where is this?",
                    color: "#1E90FF", timestamp: now.addingTimeInterval(-95), messageType: "user_intro"),
                ChatLine(
                    id: "3", userId: "12", login: "nightbot", displayName: "Nightbot",
                    text: "Guess today's rounds at guessr.dana.lol", color: "#8A2BE2",
                    badges: ["moderator": "1"], timestamp: now.addingTimeInterval(-40)),
                ChatLine(
                    id: "4", userId: "11", login: "roadwatcher", displayName: "RoadWatcher", text: "looks like Utah Kappa",
                    color: "#1E90FF",
                    fragments: [.text("looks like Utah "), .emote(id: "25", text: "Kappa")],
                    timestamp: now.addingTimeInterval(-5)),
                ChatLine(
                    id: "5", userId: "13", login: "kate", displayName: "Kate", text: "a year of van", color: "#00FF7F",
                    badges: ["subscriber": "12"], timestamp: now.addingTimeInterval(-3), kind: "resub",
                    notice: "Kate subscribed at Tier 1. They've subscribed for 12 months!"),
                ChatLine(
                    id: "6", userId: "14", login: "vanfan", displayName: "vanfan", text: "", fragments: [],
                    timestamp: now.addingTimeInterval(-1), kind: "raid", notice: "5 raiders from vanfan have joined!"),
                ChatLine(
                    id: "7", userId: "15", login: "tripbot", displayName: "tripbot",
                    text: "@RoadWatcher Dana is near Moab, Utah", timestamp: now,
                    reply: ChatReply(parentId: "2", login: "roadwatcher", displayName: "RoadWatcher", text: "where is this?")),
            ],
            mayModerate: true
        )
        .navigationTitle("Chat")
    }
    .environment(Account(store: MemorySessionStore()))
}

#Preview("User card") {
    UserCard(
        displayName: "RoadWatcher", login: "roadwatcher", badges: ["★", "bot"], subtitles: ["formerly road_watcher"],
        recent: ["where is this?", "looks like Utah Kappa"]
    ) {
        TwitchUser(
            id: "11", login: "roadwatcher", displayName: "RoadWatcher",
            profileImageUrl: "", createdAt: Date(timeIntervalSince1970: 1_481_747_548))
    } details: {
        [UserFact("Miles", "1,204.5")]
    } extras: {
        Button("Time out") {}
    }
}
