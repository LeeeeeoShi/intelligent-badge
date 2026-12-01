import AVFoundation
import CoreTransferable
import ImageIO
import UniformTypeIdentifiers

struct LibraryMedia: Transferable {
    let url: URL

    static var transferRepresentation: some TransferRepresentation {
        FileRepresentation(importedContentType: .image) { try stage($0.file) }
        FileRepresentation(importedContentType: .movie) { try stage($0.file) }
    }

    private static func stage(_ source: URL) throws -> LibraryMedia {
        let size = try source.resourceValues(forKeys: [.fileSizeKey]).fileSize ?? 0
        guard size <= 120 * 1024 * 1024 else { throw BadgeError.mediaTooLarge }
        let file = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
            .appendingPathExtension(source.pathExtension)
        try FileManager.default.copyItem(at: source, to: file)
        return LibraryMedia(url: file)
    }
}

struct PreparedMedia {
    let data: Data
    let thumbnail: CGImage
    let seconds: Double?
}

enum BadgeMedia {
    static func prepare(_ url: URL, slot: MediaSlot) async throws -> PreparedMedia {
        try Task.checkCancellation()

        var packet = BadgePacket()
        if !slot.isClip {
            let options = [
                kCGImageSourceCreateThumbnailFromImageAlways: true,
                kCGImageSourceCreateThumbnailWithTransform: true,
                kCGImageSourceThumbnailMaxPixelSize: 2048,
            ] as CFDictionary
            guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
                  let image = CGImageSourceCreateThumbnailAtIndex(source, 0, options) else {
                throw BadgeError.unreadableMedia
            }
            let preview = try addFrame(image, to: &packet)
            return try PreparedMedia(data: packet.finish(slot: slot), thumbnail: preview, seconds: nil)
        }

        let asset = AVURLAsset(url: url)
        let duration = try await asset.load(.duration)
        let seconds = duration.seconds
        guard seconds.isFinite, seconds >= 2.0 / Double(BadgePacket.clipFPS) else {
            throw BadgeError.shortVideo
        }
        let count = Int(min(Double(BadgePacket.maxFrames), (seconds * Double(BadgePacket.clipFPS)).rounded(.down)))
        let generator = AVAssetImageGenerator(asset: asset)
        generator.appliesPreferredTrackTransform = true
        generator.maximumSize = CGSize(width: 1280, height: 1280)
        generator.requestedTimeToleranceBefore = CMTime(value: 1, timescale: 60)
        generator.requestedTimeToleranceAfter = CMTime(value: 1, timescale: 60)
        var first: CGImage?
        for index in 0..<count {
            try Task.checkCancellation()
            let time = CMTime(value: Int64(2 * index + 1), timescale: Int32(2 * BadgePacket.clipFPS))
            let frame = try await generator.image(at: time)
            let preview = try addFrame(frame.image, to: &packet)
            if first == nil { first = preview }
        }
        guard let first else { throw BadgeError.unreadableMedia }
        return try PreparedMedia(data: packet.finish(slot: slot), thumbnail: first,
                                 seconds: Double(count) / Double(BadgePacket.clipFPS))
    }

    private static func addFrame(_ source: CGImage, to packet: inout BadgePacket) throws -> CGImage {
        let size = BadgePacket.width
        let layout = CGBitmapInfo.byteOrder32Big.rawValue | CGImageAlphaInfo.premultipliedLast.rawValue
        guard let context = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8,
                                      bytesPerRow: size * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                      bitmapInfo: layout),
              let storage = context.data else { throw BadgeError.unreadableMedia }
        let target = CGFloat(size)
        let scale = target / CGFloat(min(source.width, source.height))
        let width = CGFloat(source.width) * scale
        let height = CGFloat(source.height) * scale
        context.setFillColor(red: 0, green: 0, blue: 0, alpha: 1)
        context.fill(CGRect(x: 0, y: 0, width: target, height: target))
        context.interpolationQuality = .high
        context.draw(source, in: CGRect(x: (target - width) / 2, y: (target - height) / 2,
                                        width: width, height: height))
        try packet.appendRGBA(UnsafeRawBufferPointer(start: storage, count: size * size * 4))
        guard let result = context.makeImage() else { throw BadgeError.unreadableMedia }
        return result
    }
}
