import Foundation

final class BadgeLink: NSObject, URLSessionTaskDelegate, @unchecked Sendable {
    private let endpoint: URL

    init(endpoint: URL = URL(string: "http://192.168.4.1")!) {
        self.endpoint = endpoint
    }

    func check() async throws {
        let page = try await request(path: "/", timeout: 10)
        guard page.count <= 16 * 1024,
              let html = String(data: page, encoding: .utf8),
              html.contains("<title>智能吧唧 Lite</title>"),
              html.contains("/upload?slot=") else {
            throw BadgeError.wrongDevice
        }
    }

    func upload(_ packet: Data, slot: MediaSlot) async throws {
        try await check()
        _ = try await request(path: "/upload?slot=\(slot.rawValue)", method: "POST",
                              data: packet, timeout: 120)
    }

    func syncTime(_ date: Date = .now, zone: TimeZone = .current) async throws {
        try await check()
        let epoch = Int64(date.timeIntervalSince1970)
        let offset = zone.secondsFromGMT(for: date) / 60
        _ = try await request(path: "/time?epoch=\(epoch)&offset=\(offset)", method: "POST",
                              timeout: 15)
    }

    private func request(path: String, method: String = "GET", data: Data? = nil,
                         timeout: TimeInterval) async throws -> Data {
        let url = URL(string: path, relativeTo: endpoint)!.absoluteURL
        var request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData,
                                 timeoutInterval: timeout)
        request.httpMethod = method
        if method == "POST" {
            request.setValue("lite", forHTTPHeaderField: "X-Badge")
            request.setValue("application/octet-stream", forHTTPHeaderField: "Content-Type")
        }

        let configuration = URLSessionConfiguration.ephemeral
        configuration.allowsCellularAccess = false
        configuration.timeoutIntervalForResource = timeout + 5
        configuration.connectionProxyDictionary = [:]
        let session = URLSession(configuration: configuration, delegate: self, delegateQueue: nil)
        defer { session.finishTasksAndInvalidate() }
        let result: (Data, URLResponse)
        if let data {
            result = try await session.upload(for: request, from: data)
        } else {
            result = try await session.data(for: request)
        }
        guard let http = result.1 as? HTTPURLResponse else { throw BadgeError.wrongDevice }
        guard http.statusCode == 200 else { throw BadgeError.rejected(http.statusCode) }
        return result.0
    }

    func urlSession(_ session: URLSession, task: URLSessionTask,
                    willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest,
                    completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}
