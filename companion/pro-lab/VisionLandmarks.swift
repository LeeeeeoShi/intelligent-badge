import Foundation
import Vision

struct Point: Encodable {
    let x: Double
    let y: Double
}

func center(_ region: VNFaceLandmarkRegion2D, in box: CGRect) -> Point {
    let points = region.normalizedPoints
    let mean = points.reduce(CGPoint.zero) { CGPoint(x: $0.x + $1.x, y: $0.y + $1.y) }
    return Point(x: box.minX + box.width * mean.x / Double(points.count),
                 y: 1 - box.minY - box.height * mean.y / Double(points.count))
}

let input = FileHandle.standardInput.readDataToEndOfFile()
let request = VNDetectFaceLandmarksRequest()
do {
    try VNImageRequestHandler(data: input, orientation: .up).perform([request])
} catch {
    exit(2)
}
var points: [Point] = []
if let face = request.results?.max(by: {
    $0.boundingBox.width * $0.boundingBox.height < $1.boundingBox.width * $1.boundingBox.height
}), let marks = face.landmarks,
    let leftEye = marks.leftEye,
    let rightEye = marks.rightEye,
    let mouth = marks.outerLips,
    leftEye.pointCount > 0, rightEye.pointCount > 0, mouth.pointCount > 0 {
    points = [center(leftEye, in: face.boundingBox), center(rightEye, in: face.boundingBox)]
        .sorted { $0.x < $1.x } + [center(mouth, in: face.boundingBox)]
}
FileHandle.standardOutput.write(try JSONEncoder().encode(points))
