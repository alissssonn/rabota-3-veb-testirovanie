import hashlib
import hmac
import json
import secrets
import re
from pathlib import Path
from threading import Lock
from types import SimpleNamespace
from urllib.parse import urlsplit


TRACKED_PATHS = {
    "/login", "/authenticate", "/secure", "/logout",
    "/notification_message", "/notification_message_rendered",
}
SESSION_COOKIE = re.compile(r"(?:^|[;\r\n])\s*rack\.session=([^;\r\n]+)")


def header_values(headers, name):
    return [
        str(header.get("value", {}).get("value", ""))
        for header in headers
        if header.get("name", "").lower() == name
    ]


class LoginNetworkTrace:
    def __init__(self, browser, base_url):
        self.host = urlsplit(base_url).netloc
        self.events = []
        self.key = secrets.token_bytes(32)
        self.lock = Lock()
        network = browser.network
        network.add_event_handler("before_request", self.before_request)
        network.add_event_handler("response_completed", self.response_completed)
        network.add_event_handler("fetch_error", self.fetch_error)

    def add_event(self, event_type, event, **details):
        request = event.request or {}
        address = urlsplit(request.get("url", ""))
        if address.netloc != self.host or address.path not in TRACKED_PATHS:
            return
        with self.lock:
            self.events.append({
                "event": event_type,
                "time": event.timestamp,
                "request_id": request.get("request"),
                "navigation": event.navigation,
                "redirect_count": event.redirect_count,
                "method": request.get("method"),
                "path": address.path,
                **details,
            })

    def before_request(self, message):
        event = SimpleNamespace(
            request=message.get("request"),
            timestamp=message.get("timestamp"),
            redirect_count=message.get("redirectCount"),
            navigation=message.get("navigation"),
        )
        request = event.request or {}
        cookie_value = next(
            ((cookie.get("value") or {}).get("value")
             for cookie in request.get("cookies", [])
             if cookie.get("name") == "rack.session"),
            None,
        )
        cookie_value = cookie_value or self.session_cookie_from(
            header_values(request.get("headers", []), "cookie")
        )
        self.add_event(
            "request", event,
            session_cookie_sent=cookie_value is not None,
            cookie_fingerprint=self.fingerprint(cookie_value),
        )

    @staticmethod
    def session_cookie_from(headers):
        for value in headers:
            match = SESSION_COOKIE.search(value)
            if match:
                return match.group(1).strip('"')
        return None

    def fingerprint(self, value):
        if value is None:
            return None
        return hmac.digest(self.key, value.strip('"').encode(), hashlib.sha256)

    def response_completed(self, event):
        response = event.response or {}
        headers = response.get("headers", [])
        locations = header_values(headers, "location")
        self.add_event(
            "response", event,
            status=response.get("status"),
            protocol=response.get("protocol"),
            from_cache=response.get("fromCache"),
            redirect_path=urlsplit(locations[0]).path if locations else None,
            sets_session_cookie=self.session_cookie_from(
                header_values(headers, "set-cookie")
            ) is not None,
            cookie_fingerprint=self.fingerprint(
                self.session_cookie_from(header_values(headers, "set-cookie"))
            ),
        )

    def fetch_error(self, event):
        self.add_event("network_error", event, error=event.error_text)

    def write(self, file, node_id, result, current_url):
        with self.lock:
            data = {
                "test": node_id,
                "result": result,
                "final_path": urlsplit(current_url).path,
                "events": self.safe_events(),
            }
        file = Path(file)
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open("a", encoding="utf-8") as output:
            output.write(json.dumps(data, ensure_ascii=False) + "\n")


    def safe_events(self):
        ordered = sorted(self.events, key=lambda event: event["time"] or 0)
        redirects = {}
        sanitized = []
        for original in ordered:
            event = original.copy()
            fingerprint = event.pop("cookie_fingerprint", None)
            navigation = event.pop("navigation")
            if navigation is None:
                navigation = event.get("request_id")
            redirect_count = event["redirect_count"] or 0
            key = (navigation, redirect_count)
            if (
                event["event"] == "response"
                and event["redirect_path"]
                and 300 <= (event["status"] or 0) < 400
            ):
                redirects[(navigation, redirect_count + 1)] = fingerprint
            if event["event"] == "request" and redirect_count:
                issued = redirects.get(key)
                event["session_cookie_matches_redirect"] = (
                    hmac.compare_digest(fingerprint, issued)
                    if fingerprint is not None and issued is not None else None
                )
            sanitized.append(event)
        return sanitized
