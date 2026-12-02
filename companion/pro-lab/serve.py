"""Serve the Pro phone prototype and an optional server-side chat provider."""
import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from subprocess import SubprocessError, run
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
ROOT = Path(__file__).resolve().parent


class ChatNotConfigured(RuntimeError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def reply(messages):
    endpoint = os.environ.get("BADGE_CHAT_URL", "")
    model = os.environ.get("BADGE_CHAT_MODEL", "")
    secret = os.environ.get("BADGE_CHAT_KEY", "")
    url = urlsplit(endpoint)
    local = url.scheme == "http" and url.hostname in ("127.0.0.1", "localhost", "::1")
    if not model or not (local or url.scheme == "https" and url.hostname):
        raise ChatNotConfigured("未配置聊天模型。可以先试听角色的动作和语音。")
    if url.username or url.password:
        raise ChatNotConfigured("聊天模型地址不能包含账号密码。")
    headers = {"Content-Type": "application/json"}
    if secret:
        headers["Authorization"] = f"Bearer {secret}"
    prompt = {"role": "system", "content": "你是智能吧唧里的原创角色。用用户使用的语言简短答复，最多两句。"}
    body = {"model": model, "messages": [prompt, *messages], "stream": False, "max_tokens": 180}
    request = Request(endpoint, json.dumps(body).encode(), headers=headers, method="POST")
    with build_opener(NoRedirect()).open(request, timeout=20) as response:
        raw = response.read(65537)
    if len(raw) > 65536:
        raise ValueError("Response too large")
    payload = json.loads(raw)["choices"][0]["message"]["content"]
    if not isinstance(payload, str) or not payload.strip():
        raise ValueError("Empty response")
    return payload.strip()[:700]


def parse_messages(raw):
    payload = json.loads(raw)
    messages = payload.get("messages") if isinstance(payload, dict) else None
    if not isinstance(messages, list) or not 1 <= len(messages) <= 7 or len(messages) % 2 != 1:
        raise ValueError
    validated = []
    for index, entry in enumerate(messages):
        expected = "user" if index % 2 == 0 else "assistant"
        if not isinstance(entry, dict) or entry.get("role") != expected:
            raise ValueError
        text = entry.get("content")
        if not isinstance(text, str) or not 1 <= len(text.strip()) <= 700:
            raise ValueError
        validated.append({"role": expected, "content": text.strip()})
    return validated


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, mime="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob:; media-src blob:; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, data):
        self.send(status, json.dumps(data, ensure_ascii=False).encode())

    def do_GET(self):
        path = urlsplit(self.path).path
        if path not in FILES:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "未找到页面。"})
            return
        name, mime = FILES[path]
        self.send(HTTPStatus.OK, (ROOT / name).read_bytes(), mime)

    def landmarks(self, image):
        helper = ROOT / "vision-landmarks"
        if not helper.is_file():
            self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": "可手动选择眼睛和嘴。"})
            return
        try:
            result = run([str(helper)], input=image, capture_output=True, check=True, timeout=6)
            anchors = json.loads(result.stdout)
        except (OSError, SubprocessError, ValueError):
            self.send_json(HTTPStatus.UNPROCESSABLE_ENTITY, {"error": "没有取得可用的五官位置。"})
            return
        self.send_json(HTTPStatus.OK, {"anchors": anchors})

    def do_POST(self):
        if self.path not in ("/api/chat", "/api/landmarks"):
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "未找到接口。"})
            return
        if self.headers.get("X-Badge-Pro") != "1":
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "请从原型页面提交。"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            limit = 600_000 if self.path == "/api/landmarks" else 8192
            if not 0 < length <= limit:
                raise ValueError
            raw = self.rfile.read(length)
            if self.path == "/api/landmarks":
                self.landmarks(raw)
                return
            messages = parse_messages(raw)
        except (ValueError, UnicodeError):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "对话格式有误，请缩短输入后重试。"})
            return
        try:
            text = reply(messages)
        except ChatNotConfigured as error:
            self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(error)})
        except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError):
            self.send_json(HTTPStatus.BAD_GATEWAY, {"error": "模型没有返回可用的回复，请稍后重试。"})
        else:
            self.send_json(HTTPStatus.OK, {"reply": text})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8042)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
