import PhotosUI
import SwiftUI
#if os(iOS)
import UIKit
#endif

@main
struct BadgeCompanion: App {
    var body: some Scene {
        WindowGroup { CompanionView() }
    }
}

struct CompanionView: View {
    @Environment(\.openURL) private var openURL
    @State private var slot = MediaSlot.photo1
    @State private var selection: PhotosPickerItem?
    @State private var prepared: PreparedMedia?
    @State private var processing = false
    @State private var busy = false
    @State private var connected = false
    @State private var uploadProgress: Double?
    @State private var uploadFailed = false
    @State private var mediaStatus = ""
    @State private var deviceStatus = "等待连接设备"
    private let link = BadgeLink()
    private let accent = Color(red: 0.71, green: 0.78, blue: 1)

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 22) {
                    connectionCard
                    mediaCard
                }
                .frame(maxWidth: 520)
                .padding(20)
                .frame(maxWidth: .infinity)
            }
            .background(Color(red: 0.05, green: 0.07, blue: 0.12))
            .navigationTitle("智能吧唧")
            #if os(iOS)
            .navigationBarTitleDisplayMode(.inline)
            #endif
        }
        .preferredColorScheme(.dark)
        .tint(accent)
        .task(id: selection) {
            guard let selection else { return }
            await prepare(selection, slot: slot)
        }
        .onChange(of: slot.isClip) {
            selection = nil
            prepared = nil
            processing = false
            mediaStatus = ""
            uploadFailed = false
        }
    }

    private var connectionCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            Label("连接吧唧", systemImage: "wifi").font(.headline)
            Text("长按吧唧按键约两秒。到系统「设置 → 无线局域网」加入 Badge-Lite 热点，使用吧唧屏幕上的密码。")
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            Label(deviceStatus, systemImage: connected ? "checkmark.circle.fill" : "circle.dotted")
                .font(.footnote)
                .foregroundStyle(connected ? Color.green : Color.secondary)
                .fixedSize(horizontal: false, vertical: true)
            ViewThatFits(in: .horizontal) {
                HStack {
                    connectionButton
                    syncButton
                }
                VStack(alignment: .leading) {
                    connectionButton
                    syncButton
                }
            }
            #if os(iOS)
            if !connected {
                Button("检查本地网络权限") {
                    if let url = URL(string: UIApplication.openSettingsURLString) { openURL(url) }
                }
                .font(.footnote)
                .disabled(busy)
            }
            #endif
        }
        .padding(18)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(.white.opacity(0.06), in: RoundedRectangle(cornerRadius: 22))
    }

    private var connectionButton: some View {
        Button("检查连接") {
            runRequest("已连接 Lite") { try await link.check() }
        }
        .buttonStyle(.bordered)
        .disabled(busy)
    }

    private var syncButton: some View {
        Button("同步时间") {
            runRequest("设备时间已同步") { try await link.syncTime() }
        }
        .buttonStyle(.bordered)
        .disabled(busy)
    }

    private var mediaCard: some View {
        VStack(alignment: .leading, spacing: 14) {
            Label("圆屏素材", systemImage: "photo.on.rectangle").font(.headline)
            Picker("保存位置", selection: $slot) {
                ForEach(MediaSlot.allCases) { item in Text(item.title).tag(item) }
            }
            .pickerStyle(.segmented)
            .disabled(busy || processing)

            preview.frame(width: 200, height: 200)
                .frame(maxWidth: .infinity)
                .padding(.vertical, 4)

            if let duration = prepared?.seconds {
                Text("已裁切 \(duration.formatted(.number.precision(.fractionLength(1)))) 秒 · 静音循环")
                    .font(.footnote).foregroundStyle(.secondary)
            } else if slot.isClip {
                Text("使用视频开头最多 3 秒，静音循环。").font(.footnote).foregroundStyle(.secondary)
            }

            PhotosPicker(selection: $selection, matching: slot.isClip ? .videos : .images) {
                Label(slot.isClip ? "选取视频" : "选取图片", systemImage: "photo.badge.plus")
            }
            .buttonStyle(.bordered)
            .disabled(busy || processing)
            Button {
                guard let media = prepared else { return }
                upload(media.data, to: slot)
            } label: {
                Label(uploadFailed ? "重试上传" : "上传到吧唧", systemImage: "arrow.up.circle.fill")
                    .frame(maxWidth: .infinity, minHeight: 25)
            }
            .buttonStyle(.borderedProminent)
            .disabled(prepared == nil || busy || processing)
            if let uploadProgress {
                ProgressView(value: uploadProgress)
                    .accessibilityLabel("发送进度")
            }
            if !mediaStatus.isEmpty {
                Text(mediaStatus).font(.footnote).foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
        .padding(18)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(.white.opacity(0.06), in: RoundedRectangle(cornerRadius: 22))
    }

    private var preview: some View {
        ZStack {
            Circle().fill(RadialGradient(colors: [.indigo.opacity(0.55), .black],
                                         center: .topTrailing, startRadius: 0, endRadius: 200))
            if let media = prepared {
                Image(decorative: media.thumbnail, scale: 1)
                    .resizable().scaledToFill().clipShape(Circle())
            } else if processing {
                ProgressView()
            } else {
                Image(systemName: slot.isClip ? "film" : "photo")
                    .font(.system(size: 32, weight: .light))
                    .foregroundStyle(accent)
            }
            Circle().strokeBorder(accent.opacity(0.4), lineWidth: 1)
        }
        .accessibilityLabel("圆屏裁切预览")
    }

    @MainActor
    private func prepare(_ item: PhotosPickerItem, slot: MediaSlot) async {
        processing = true
        uploadFailed = false
        prepared = nil
        mediaStatus = "正在裁切素材…"
        defer { if !Task.isCancelled { processing = false } }
        do {
            guard let file = try await item.loadTransferable(type: LibraryMedia.self) else {
                throw BadgeError.unreadableMedia
            }
            defer { try? FileManager.default.removeItem(at: file.url) }
            try Task.checkCancellation()
            let result = try await BadgeMedia.prepare(file.url, slot: slot)
            try Task.checkCancellation()
            prepared = result
            mediaStatus = "素材已准备好。"
        } catch {
            if !Task.isCancelled { mediaStatus = error.localizedDescription }
        }
    }

    @MainActor
    private func upload(_ data: Data, to destination: MediaSlot) {
        guard !busy else { return }
        busy = true
        uploadProgress = 0
        uploadFailed = false
        mediaStatus = "正在检查连接…"
        Task { @MainActor in
            defer {
                busy = false
                uploadProgress = nil
            }
            do {
                try await link.upload(data, slot: destination) { fraction in
                    Task { @MainActor in
                        guard let current = uploadProgress, fraction >= current else { return }
                        uploadProgress = fraction
                        mediaStatus = fraction >= 1 ? "素材已发送，等待吧唧校验并保存…"
                            : "正在发送 \(Int(fraction * 100))%"
                    }
                }
                connected = true
                deviceStatus = "已保存到\(destination.title)"
                mediaStatus = "素材已保存。退出热点后可在吧唧上查看。"
            } catch {
                uploadFailed = true
                if let error = error as? BadgeError {
                    mediaStatus = error.localizedDescription
                } else {
                    connected = false
                    mediaStatus = "传输中断。素材仍在手机上，请重新连接吧唧后重试。"
                }
            }
        }
    }

    private func runRequest(_ success: String, operation: @escaping () async throws -> Void) {
        guard !busy else { return }
        busy = true
        deviceStatus = "正在与吧唧通信，请保持 Wi‑Fi 连接…"
        Task { @MainActor in
            defer { busy = false }
            do {
                try await operation()
                connected = true
                deviceStatus = success
            } catch let error as BadgeError {
                if case .wrongDevice = error { connected = false }
                deviceStatus = error.localizedDescription
            } catch {
                connected = false
                deviceStatus = "连接中断。请检查本地网络权限和吧唧 Wi‑Fi，再重试。"
            }
        }
    }
}
