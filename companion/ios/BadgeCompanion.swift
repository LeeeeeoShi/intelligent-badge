import CoreBluetooth
import PhotosUI
import SwiftUI
import UIKit

@main
struct BadgeCompanion: App {
    var body: some Scene {
        WindowGroup { CompanionView() }
    }
}

final class BadgeDiscovery: NSObject, ObservableObject, CBCentralManagerDelegate {
    static let service = CBUUID(string: "C01F6AB4-4FC4-4FEA-A5D4-06779AA84927")
    @Published private(set) var devices: [String] = []
    @Published private(set) var status = "可扫描广播工程服务的样机。"
    @Published private(set) var scanning = false
    private var central: CBCentralManager?
    private var stopScan: DispatchWorkItem?
    private var seen = Set<UUID>()

    func scan() {
        if let central {
            begin(central)
        } else {
            status = "正在启动蓝牙…"
            central = CBCentralManager(delegate: self, queue: .main)
        }
    }

    private func begin(_ central: CBCentralManager) {
        guard central.state == .poweredOn else {
            status = "请打开蓝牙，并允许本 App 使用蓝牙。"
            return
        }
        stopScan?.cancel()
        seen.removeAll()
        devices.removeAll()
        scanning = true
        status = "正在扫描附近样机…"
        central.scanForPeripherals(withServices: [Self.service])
        let work = DispatchWorkItem { [weak self] in
            guard let self else { return }
            central.stopScan()
            self.scanning = false
            self.status = self.devices.isEmpty ? "未发现样机。检查工程固件是否正在广播。" : "扫描完成。"
        }
        stopScan = work
        DispatchQueue.main.asyncAfter(deadline: .now() + 10, execute: work)
    }

    func centralManagerDidUpdateState(_ central: CBCentralManager) {
        if central.state == .poweredOn {
            begin(central)
        } else if central.state != .unknown && central.state != .resetting {
            stopScan?.cancel()
            scanning = false
            status = "蓝牙不可用。请检查权限和蓝牙开关。"
        }
    }

    func centralManager(_ central: CBCentralManager, didDiscover peripheral: CBPeripheral,
                        advertisementData: [String: Any], rssi RSSI: NSNumber) {
        guard scanning, seen.insert(peripheral.identifier).inserted else { return }
        let name = peripheral.name ?? "智能吧唧样机"
        devices.append("\(name)  \(peripheral.identifier.uuidString.prefix(6))")
    }
}

struct CompanionView: View {
    @StateObject private var discovery = BadgeDiscovery()
    @State private var photo: PhotosPickerItem?
    @State private var preview: UIImage?
    @State private var exported: URL?
    @State private var status = "选取照片预览圆屏裁切。"

    var body: some View {
        NavigationStack {
            List {
                Section("圆屏素材") {
                    if let preview {
                        Image(uiImage: preview).resizable().scaledToFit()
                            .frame(maxWidth: 200).clipShape(Circle())
                            .accessibilityLabel("圆屏预览")
                    }
                    PhotosPicker("选取图片", selection: $photo, matching: .images)
                    if let exported { ShareLink(item: exported) { Text("导出 360 × 360 JPEG") } }
                    Text(status).font(.footnote)
                }
                Section("工程样机") {
                    Button("扫描附近吧唧", action: discovery.scan).disabled(discovery.scanning)
                    ForEach(discovery.devices, id: \.self) { Text($0) }
                    Text(discovery.status).font(.footnote)
                }
            }
            .navigationTitle("智能吧唧")
            .task(id: photo) { await preparePhoto() }
        }
    }

    private func preparePhoto() async {
        if let exported { try? FileManager.default.removeItem(at: exported) }
        exported = nil
        preview = nil
        guard let photo else { return }
        do {
            guard let data = try await photo.loadTransferable(type: Data.self),
                  !Task.isCancelled, data.count <= 24 * 1024 * 1024,
                  let image = UIImage(data: data), image.size.width > 0, image.size.height > 0 else {
                if !Task.isCancelled { status = "请选择 24 MB 以内的可读取图片。" }
                return
            }
            let scale = 360 / min(image.size.width, image.size.height)
            let width = image.size.width * scale
            let height = image.size.height * scale
            let format = UIGraphicsImageRendererFormat()
            format.scale = 1
            let result = UIGraphicsImageRenderer(size: CGSize(width: 360, height: 360), format: format).image { _ in
                image.draw(in: CGRect(x: (360 - width) / 2, y: (360 - height) / 2, width: width, height: height))
            }
            guard let jpeg = result.jpegData(compressionQuality: 0.88), !Task.isCancelled else { return }
            let file = FileManager.default.temporaryDirectory.appendingPathComponent("badge-\(UUID().uuidString).jpg")
            try jpeg.write(to: file, options: [.atomic, .completeFileProtection])
            preview = result
            exported = file
            status = "图片已裁好，可导出 JPEG。"
        } catch {
            if !Task.isCancelled { status = "这张图片未能读取或保存。" }
        }
    }
}
