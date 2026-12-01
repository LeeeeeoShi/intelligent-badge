import Foundation

enum MediaSlot: Int, CaseIterable, Identifiable {
    case photo1, photo2, clip

    var id: Int { rawValue }
    var title: String {
        switch self {
        case .photo1: "图片 1"
        case .photo2: "图片 2"
        case .clip: "循环短片"
        }
    }

    var isClip: Bool { self == .clip }
}

enum BadgeError: LocalizedError {
    case unreadableMedia, mediaTooLarge, shortVideo, wrongDevice, rejected(Int)

    var errorDescription: String? {
        switch self {
        case .unreadableMedia: "素材无法读取，请换一张图片或一个 MP4 短片。"
        case .mediaTooLarge: "素材超过 120 MB，请先在手机上裁剪。"
        case .shortVideo: "请选择至少 0.34 秒的视频。"
        case .wrongDevice: "没有找到 Lite 样机。请确认手机已加入吧唧的 Wi‑Fi。"
        case let .rejected(status):
            status == 400 ? "设备未完整收到素材，请保持连接后重试。"
                          : "设备没有保存这次更改，请重试（HTTP \(status)）。"
        }
    }
}

struct BadgePacket {
    static let width = 360
    static let bytesPerFrame = width * width * 2
    static let maxFrames = 18
    static let clipFPS = 6
    private static let table: [UInt32] = (0..<256).map { offset in
        (0..<8).reduce(UInt32(offset)) { crc, _ in
            (crc >> 1) ^ ((crc & 1) != 0 ? 0xedb88320 : 0)
        }
    }

    private var packet = Data(repeating: 0, count: 16)
    private var crc: UInt32 = 0xffffffff
    private var frames = 0

    mutating func appendRGBA(_ rgba: UnsafeRawBufferPointer) throws {
        guard rgba.count == Self.bytesPerFrame * 2, frames < Self.maxFrames else {
            throw BadgeError.unreadableMedia
        }

        let source = rgba.bindMemory(to: UInt8.self)
        var rgb565 = Data(capacity: Self.bytesPerFrame)
        rgb565.count = Self.bytesPerFrame
        var checksum = crc
        rgb565.withUnsafeMutableBytes { bytes in
            let output = bytes.bindMemory(to: UInt8.self)
            for pixel in 0..<(Self.width * Self.width) {
                let index = pixel * 4
                let r = source[index], g = source[index + 1], b = source[index + 2]
                let high = (r & 0xf8) | (g >> 5)
                let low = ((g & 0x1c) << 3) | (b >> 3)
                output[pixel * 2] = high
                output[pixel * 2 + 1] = low
                checksum = (checksum >> 8) ^ Self.table[Int((checksum ^ UInt32(high)) & 255)]
                checksum = (checksum >> 8) ^ Self.table[Int((checksum ^ UInt32(low)) & 255)]
            }
        }
        crc = checksum
        packet.append(rgb565)
        frames += 1
    }

    mutating func finish(slot: MediaSlot) throws -> Data {
        guard slot.isClip ? frames >= 2 : frames == 1 else {
            throw BadgeError.unreadableMedia
        }
        let fps = UInt8(slot.isClip ? Self.clipFPS : 0)
        let length = UInt32(frames * Self.bytesPerFrame)
        let checksum = crc ^ 0xffffffff
        var header: [UInt8] = [0x42, 0x44, 0x47, 0x31, UInt8(frames), fps, 0, 0]
        for field in [length, checksum] {
            for shift in [0, 8, 16, 24] { header.append(UInt8(truncatingIfNeeded: field >> shift)) }
        }
        packet.replaceSubrange(0..<16, with: header)
        return packet
    }
}
