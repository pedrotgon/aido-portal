import AppKit
import Foundation
import Darwin

final class LauncherController: NSObject, NSApplicationDelegate, NSWindowDelegate {
    private let root = Bundle.main.bundleURL.deletingLastPathComponent().deletingLastPathComponent()
    private var window: NSWindow!
    private var processes: [Process] = []
    private var tunnelProcess: Process?
    private var password = ""
    private var publicURL = ""

    private let titleLabel = NSTextField(labelWithString: "Aido Portal")
    private let subtitleLabel = NSTextField(labelWithString: "Seu espaço seguro para iniciar e compartilhar o Aido")
    private let statusLabel = NSTextField(labelWithString: "Pronto para iniciar")
    private let linkField = NSTextField(labelWithString: "O link aparecerá quando o túnel estiver pronto")
    private let passwordField = NSTextField(labelWithString: "•••• •••• ••••")
    private let progress = NSProgressIndicator()
    private let startButton = NSButton(title: "Ligar Aido", target: nil, action: nil)
    private let copyLinkButton = NSButton(title: "Copiar link", target: nil, action: nil)
    private let copyPasswordButton = NSButton(title: "Copiar senha", target: nil, action: nil)
    private let stopButton = NSButton(title: "Desligar", target: nil, action: nil)
    private var steps: [NSTextField] = []

    func applicationDidFinishLaunching(_ notification: Notification) {
        NSApp.applicationIconImage = makeIcon(size: 512)
        buildWindow()
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) { self.start() }
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

    func applicationWillTerminate(_ notification: Notification) { stopAll() }

    private func buildWindow() {
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 680, height: 620),
                          styleMask: [.titled, .closable, .miniaturizable], backing: .buffered, defer: false)
        window.title = "Aido Portal Launcher"
        window.appearance = NSAppearance(named: .aqua)
        window.center()
        window.delegate = self
        window.backgroundColor = NSColor(calibratedWhite: 0.965, alpha: 1)

        let content = NSView()
        content.translatesAutoresizingMaskIntoConstraints = false
        window.contentView = content

        let icon = NSImageView(image: makeIcon(size: 76))
        icon.translatesAutoresizingMaskIntoConstraints = false
        icon.wantsLayer = true
        icon.layer?.shadowOpacity = 0.18
        icon.layer?.shadowRadius = 8

        titleLabel.font = .systemFont(ofSize: 28, weight: .bold)
        titleLabel.textColor = NSColor(calibratedWhite: 0.10, alpha: 1)
        subtitleLabel.font = .systemFont(ofSize: 13)
        subtitleLabel.textColor = NSColor(calibratedWhite: 0.34, alpha: 1)

        let headerText = NSStackView(views: [titleLabel, subtitleLabel])
        headerText.orientation = .vertical
        headerText.alignment = .leading
        headerText.spacing = 4
        let header = NSStackView(views: [icon, headerText])
        header.orientation = .horizontal
        header.alignment = .centerY
        header.spacing = 18

        let stepNames = ["1. Verificar componentes", "2. Iniciar motor local", "3. Criar proteção temporária", "4. Publicar link seguro"]
        steps = stepNames.map { name in
            let label = NSTextField(labelWithString: "○  \(name)")
            label.font = .systemFont(ofSize: 13, weight: .medium)
            label.textColor = .secondaryLabelColor
            return label
        }
        let stepStack = NSStackView(views: steps)
        stepStack.orientation = .vertical
        stepStack.alignment = .leading
        stepStack.spacing = 13

        progress.style = .spinning
        progress.controlSize = .small
        progress.isHidden = true
        statusLabel.font = .systemFont(ofSize: 13, weight: .semibold)
        statusLabel.textColor = NSColor(calibratedWhite: 0.16, alpha: 1)
        let statusRow = NSStackView(views: [progress, statusLabel])
        statusRow.orientation = .horizontal
        statusRow.spacing = 8

        linkField.font = .monospacedSystemFont(ofSize: 12, weight: .medium)
        linkField.textColor = NSColor(calibratedRed: 0.02, green: 0.35, blue: 0.57, alpha: 1)
        linkField.lineBreakMode = .byTruncatingMiddle
        passwordField.font = .monospacedSystemFont(ofSize: 16, weight: .bold)
        passwordField.textColor = NSColor(calibratedWhite: 0.10, alpha: 1)

        let linkCaption = NSTextField(labelWithString: "LINK SEGURO")
        let passwordCaption = NSTextField(labelWithString: "SENHA TEMPORÁRIA")
        [linkCaption, passwordCaption].forEach {
            $0.font = .systemFont(ofSize: 10, weight: .bold)
            $0.textColor = NSColor(calibratedWhite: 0.42, alpha: 1)
        }
        let resultStack = NSStackView(views: [linkCaption, linkField, passwordCaption, passwordField])
        resultStack.orientation = .vertical
        resultStack.alignment = .leading
        resultStack.spacing = 7
        resultStack.edgeInsets = NSEdgeInsets(top: 16, left: 16, bottom: 16, right: 16)
        resultStack.wantsLayer = true
        resultStack.layer?.backgroundColor = NSColor(calibratedWhite: 0.93, alpha: 1).cgColor
        resultStack.layer?.cornerRadius = 10

        configure(startButton, action: #selector(start))
        configure(copyLinkButton, action: #selector(copyLink))
        configure(copyPasswordButton, action: #selector(copyPassword))
        configure(stopButton, action: #selector(stopAndReset))
        [copyLinkButton, copyPasswordButton, stopButton].forEach { $0.isEnabled = false }

        let secondaryButtons = NSStackView(views: [copyLinkButton, copyPasswordButton, stopButton])
        secondaryButtons.orientation = .horizontal
        secondaryButtons.distribution = .fillEqually
        secondaryButtons.spacing = 8

        let main = NSStackView(views: [header, separator(), stepStack, statusRow, resultStack, startButton, secondaryButtons])
        main.orientation = .vertical
        main.alignment = .leading
        main.spacing = 16
        main.translatesAutoresizingMaskIntoConstraints = false
        content.addSubview(main)

        NSLayoutConstraint.activate([
            icon.widthAnchor.constraint(equalToConstant: 76), icon.heightAnchor.constraint(equalToConstant: 76),
            main.leadingAnchor.constraint(equalTo: content.leadingAnchor, constant: 34),
            main.trailingAnchor.constraint(equalTo: content.trailingAnchor, constant: -34),
            main.topAnchor.constraint(equalTo: content.topAnchor, constant: 34),
            main.bottomAnchor.constraint(lessThanOrEqualTo: content.bottomAnchor, constant: -30),
            separator().heightAnchor.constraint(equalToConstant: 1),
            resultStack.widthAnchor.constraint(equalTo: main.widthAnchor),
            startButton.widthAnchor.constraint(equalTo: main.widthAnchor),
            secondaryButtons.widthAnchor.constraint(equalTo: main.widthAnchor)
        ])
    }

    private func configure(_ button: NSButton, action: Selector) {
        button.target = self
        button.action = action
        button.bezelStyle = .rounded
        button.controlSize = .large
    }

    private func separator() -> NSBox {
        let box = NSBox()
        box.boxType = .separator
        return box
    }

    @objc private func start() {
        startButton.isEnabled = false
        progress.isHidden = false
        progress.startAnimation(nil)
        password = generatePassword()
        passwordField.stringValue = password
        updateStep(0, active: true)
        statusLabel.stringValue = "Verificando o Aido..."

        DispatchQueue.global(qos: .userInitiated).async {
            guard FileManager.default.fileExists(atPath: self.root.appendingPathComponent("antigravidade/backend/.venv/bin/python").path),
                  FileManager.default.fileExists(atPath: self.root.appendingPathComponent(".tools/cloudflared").path) else {
                return self.fail("Componentes do Aido não foram encontrados.")
            }
            self.markStep(0)
            self.updateStep(1, active: true)
            self.setStatus("Iniciando backend e interface...")
            self.launchServices()
            guard self.waitFor("http://127.0.0.1:8100/health", seconds: 30),
                  self.waitFor("http://127.0.0.1:3100", seconds: 30) else {
                return self.fail("O motor não respondeu nas portas reservadas do Aido.")
            }
            self.markStep(1)
            self.updateStep(2, active: true)
            self.setStatus("Gerando senha e sessão protegida...")
            Thread.sleep(forTimeInterval: 0.5)
            self.markStep(2)
            self.updateStep(3, active: true)
            self.setStatus("Criando link HTTPS temporário...")
            self.launchTunnel()
        }
    }

    private func launchServices() {
        let session = UUID().uuidString.replacingOccurrences(of: "-", with: "")
        let backend = process(executable: root.appendingPathComponent("antigravidade/backend/.venv/bin/python"),
                              arguments: ["-m", "app.server"], directory: root.appendingPathComponent("antigravidade/backend"),
                              environment: ["AIDO_ACCESS_PASSWORD": password, "AIDO_ACCESS_SESSION": session, "AIDO_PORT": "8100"])
        let frontend = process(executable: URL(fileURLWithPath: "/usr/local/bin/npm"),
                               arguments: ["run", "dev", "--", "--host", "127.0.0.1", "--port", "3100"],
                               directory: root.appendingPathComponent("antigravidade/ui"), environment: ["AIDO_BACKEND_URL": "http://127.0.0.1:8100"])
        processes = [backend, frontend]
        try? backend.run()
        try? frontend.run()
    }

    private func launchTunnel() {
        let tunnel = process(executable: root.appendingPathComponent(".tools/cloudflared"),
                             arguments: ["tunnel", "--url", "http://127.0.0.1:3100", "--no-autoupdate"],
                             directory: root, environment: [:])
        let pipe = Pipe()
        tunnel.standardOutput = pipe
        tunnel.standardError = pipe
        pipe.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let text = String(data: handle.availableData, encoding: .utf8) ?? ""
            guard let match = text.range(of: #"https://[a-z0-9-]+\.trycloudflare\.com"#, options: .regularExpression) else { return }
            let url = String(text[match])
            DispatchQueue.main.async { self?.ready(url) }
        }
        tunnelProcess = tunnel
        processes.append(tunnel)
        do { try tunnel.run() } catch { fail("Não foi possível iniciar o Cloudflare Tunnel.") }
    }

    private func process(executable: URL, arguments: [String], directory: URL, environment extra: [String: String]) -> Process {
        let p = Process()
        p.executableURL = executable
        p.arguments = arguments
        p.currentDirectoryURL = directory
        var env = ProcessInfo.processInfo.environment
        let originalPath = env["PATH"] ?? ""
        env["PATH"] = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:" + originalPath
        extra.forEach { env[$0.key] = $0.value }
        p.environment = env
        p.standardOutput = FileHandle.nullDevice
        p.standardError = FileHandle.nullDevice
        return p
    }

    private func waitFor(_ address: String, seconds: Int) -> Bool {
        for _ in 0..<(seconds * 2) {
            let semaphore = DispatchSemaphore(value: 0)
            var success = false
            URLSession.shared.dataTask(with: URL(string: address)!) { _, response, _ in
                success = (response as? HTTPURLResponse)?.statusCode == 200
                semaphore.signal()
            }.resume()
            _ = semaphore.wait(timeout: .now() + 1)
            if success { return true }
            Thread.sleep(forTimeInterval: 0.5)
        }
        return false
    }

    private func ready(_ url: String) {
        guard publicURL.isEmpty else { return }
        publicURL = url
        try? url.write(to: root.appendingPathComponent(".aido-session-url"), atomically: true, encoding: .utf8)
        let secretFile = root.appendingPathComponent(".aido-session-password")
        try? password.write(to: secretFile, atomically: true, encoding: .utf8)
        try? FileManager.default.setAttributes([.posixPermissions: 0o600], ofItemAtPath: secretFile.path)
        markStep(3)
        statusLabel.stringValue = "Aido online e protegido"
        linkField.stringValue = url
        progress.stopAnimation(nil)
        progress.isHidden = true
        [copyLinkButton, copyPasswordButton, stopButton].forEach { $0.isEnabled = true }
        
        var countdown = 10
        startButton.title = "Aguarde (\(countdown)s)"
        startButton.isEnabled = false
        startButton.action = #selector(openAido)
        
        Timer.scheduledTimer(withTimeInterval: 1.0, repeats: true) { [weak self] timer in
            guard let self = self else {
                timer.invalidate()
                return
            }
            if self.publicURL.isEmpty {
                timer.invalidate()
                self.startButton.title = "Ligar Aido"
                self.startButton.action = #selector(self.start)
                return
            }
            countdown -= 1
            if countdown <= 0 {
                timer.invalidate()
                self.startButton.title = "Abrir Aido"
                self.startButton.isEnabled = true
            } else {
                self.startButton.title = "Aguarde (\(countdown)s)"
            }
        }
    }

    private func fail(_ message: String) {
        DispatchQueue.main.async {
            self.stopAll()
            self.statusLabel.stringValue = message
            self.progress.stopAnimation(nil)
            self.progress.isHidden = true
            self.startButton.isEnabled = true
        }
    }

    private func updateStep(_ index: Int, active: Bool) {
        DispatchQueue.main.async {
            let text = self.steps[index].stringValue.dropFirst(3)
            self.steps[index].stringValue = "●  \(text)"
            self.steps[index].textColor = NSColor(calibratedRed: 0.02, green: 0.35, blue: 0.57, alpha: 1)
        }
    }

    private func markStep(_ index: Int) {
        DispatchQueue.main.async {
            let text = self.steps[index].stringValue.dropFirst(3)
            self.steps[index].stringValue = "✓  \(text)"
            self.steps[index].textColor = .systemGreen
        }
    }

    private func setStatus(_ text: String) { DispatchQueue.main.async { self.statusLabel.stringValue = text } }

    @objc private func copyLink() { copy(publicURL) }
    @objc private func copyPassword() { copy(password) }
    @objc private func openAido() { if let url = URL(string: publicURL) { NSWorkspace.shared.open(url) } }
    private func copy(_ value: String) { NSPasteboard.general.clearContents(); NSPasteboard.general.setString(value, forType: .string) }

    private func resetStep(_ index: Int) {
        DispatchQueue.main.async {
            let text = self.steps[index].stringValue.dropFirst(3)
            self.steps[index].stringValue = "○  \(text)"
            self.steps[index].textColor = .secondaryLabelColor
        }
    }

    @objc private func stopAndReset() {
        stopAll()
        DispatchQueue.main.async {
            self.publicURL = ""
            self.password = ""
            self.statusLabel.stringValue = "Pronto para iniciar"
            self.linkField.stringValue = "Nenhum link gerado"
            self.passwordField.stringValue = "****"
            self.progress.isHidden = true
            self.progress.stopAnimation(nil)
            for i in 0..<self.steps.count {
                self.resetStep(i)
            }
            self.startButton.isEnabled = true
            self.startButton.title = "Ligar Aido"
            self.startButton.action = #selector(self.start)
            [self.copyLinkButton, self.copyPasswordButton, self.stopButton].forEach { $0.isEnabled = false }
        }
    }

    private func stopAll() {
        processes.reversed().forEach { process in
            if process.isRunning {
                terminateTree(process.processIdentifier)
                process.terminate()
            }
        }
        processes.removeAll()
        tunnelProcess = nil
        try? FileManager.default.removeItem(at: root.appendingPathComponent(".aido-session-url"))
        try? FileManager.default.removeItem(at: root.appendingPathComponent(".aido-session-password"))
    }

    private func terminateTree(_ pid: Int32) {
        let lookup = Process()
        let output = Pipe()
        lookup.executableURL = URL(fileURLWithPath: "/usr/bin/pgrep")
        lookup.arguments = ["-P", String(pid)]
        lookup.standardOutput = output
        try? lookup.run()
        lookup.waitUntilExit()
        let data = output.fileHandleForReading.readDataToEndOfFile()
        let children = (String(data: data, encoding: .utf8) ?? "").split(separator: "\n").compactMap { Int32($0) }
        children.forEach { terminateTree($0) }
        Darwin.kill(pid, SIGTERM)
    }

    private func generatePassword() -> String {
        let alphabet = Array("ABCDEFGHJKLMNPQRSTUVWXYZ23456789")
        return (0..<3).map { _ in String((0..<4).map { _ in alphabet.randomElement()! }) }.joined(separator: "-")
    }

    private func makeIcon(size: CGFloat) -> NSImage {
        let image = NSImage(size: NSSize(width: size, height: size))
        image.lockFocus()
        NSColor(calibratedRed: 0.02, green: 0.35, blue: 0.57, alpha: 1).setFill()
        NSBezierPath(rect: NSRect(x: 0, y: 0, width: size, height: size)).fill()
        let colors: [NSColor] = [.systemRed, .systemPink, .systemPurple, .systemBlue, .systemTeal, .systemGreen]
        let stripe = size * 0.14 / CGFloat(colors.count)
        for (i, color) in colors.enumerated() {
            color.setFill()
            NSBezierPath(rect: NSRect(x: CGFloat(i) * size / CGFloat(colors.count), y: size * 0.86, width: size / CGFloat(colors.count) + stripe, height: size * 0.14)).fill()
        }
        let attrs: [NSAttributedString.Key: Any] = [.font: NSFont.systemFont(ofSize: size * 0.46, weight: .bold), .foregroundColor: NSColor.white]
        let text = NSAttributedString(string: "A", attributes: attrs)
        let textSize = text.size()
        text.draw(at: NSPoint(x: (size - textSize.width) / 2, y: (size - textSize.height) / 2 - size * 0.03))
        image.unlockFocus()
        return image
    }
}

let app = NSApplication.shared
let delegate = LauncherController()
app.delegate = delegate
app.setActivationPolicy(.regular)
app.run()
