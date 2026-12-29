import re
import sys
import threading
from datetime import datetime


ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
TIME_RE = re.compile(r"^\[(\d{1,2}:\d{2}:\d{2})\]\s*")
ERROR_WORDS = re.compile(r"\b(error|traceback|exception|failed|fatal|could not|connection refused|timed out)\b", re.I)
WARN_WORDS = re.compile(r"\b(warn|warning|retry|retrying|relogin|too soon|stuck|not loaded|failed after|attempt)\b", re.I)
CHAT_HINTS = ("[PARTY]", "[GUILD]", "[WHISPER]", "zone~", "guild~", "party~")


def parse_line(raw):
    original = str(raw)
    had_magenta = "\x1b[35m" in original or "\x1b[95m" in original
    had_red = "\x1b[31m" in original or "\x1b[91m" in original
    had_yellow = "\x1b[33m" in original or "\x1b[93m" in original
    text = ANSI_RE.sub("", original).replace("\r", "").strip()
    if not text:
        return None
    stamp = datetime.now().strftime("%H:%M:%S")
    match = TIME_RE.match(text)
    if match:
        stamp = match.group(1).rjust(8, "0")
        text = text[match.end():]
    level = "INFO"
    upper = text.upper()
    if had_magenta or any(hint in text for hint in CHAT_HINTS) or upper.startswith("CHAT "):
        level = "CHAT"
    elif "[DEBUG]" in upper or upper.startswith("DEBUG "):
        level = "DEBUG"
    elif had_red or ERROR_WORDS.search(text):
        level = "ERROR"
    elif had_yellow or WARN_WORDS.search(text):
        level = "WARN"
    return {"time": stamp, "level": level, "text": text}


class LogRouter:
    def __init__(self):
        self._lock = threading.RLock()
        self._targets = {}
        self._buffers = {}
        self._original_out = sys.stdout
        self._original_err = sys.stderr
        self._installed = False

    def install(self):
        if self._installed:
            return
        router = self

        class Stream:
            def __init__(self, original):
                self._original = original

            def write(self, data):
                if not isinstance(data, str):
                    data = str(data)
                return router.write(data)

            def flush(self):
                router.flush()

            def isatty(self):
                return False

            def fileno(self):
                return self._original.fileno()

            @property
            def encoding(self):
                return getattr(self._original, "encoding", "utf-8")

            def writable(self):
                return True

        sys.stdout = Stream(self._original_out)
        sys.stderr = Stream(self._original_err)
        self._installed = True

    def bind(self, tab):
        self._targets[threading.get_ident()] = tab
        self._buffers[threading.get_ident()] = ""

    def unbind(self):
        ident = threading.get_ident()
        self._targets.pop(ident, None)
        self._buffers.pop(ident, None)

    def write(self, data):
        if not self._installed:
            return self._original_out.write(data)
        ident = threading.get_ident()
        target = self._targets.get(ident)
        if target is None:
            try:
                return self._original_out.write(data)
            except Exception:
                return len(data)
        with self._lock:
            buffer = self._buffers.get(ident, "") + data
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if line:
                    try:
                        target.feed_line(line)
                    except Exception:
                        pass
            if len(buffer) > 8192:
                try:
                    target.feed_line(buffer)
                except Exception:
                    pass
                buffer = ""
            self._buffers[ident] = buffer
        return len(data)

    def flush(self):
        ident = threading.get_ident()
        target = self._targets.get(ident)
        if target is None:
            try:
                self._original_out.flush()
            except Exception:
                pass
            return
        with self._lock:
            buffer = self._buffers.get(ident, "")
            if buffer:
                self._buffers[ident] = ""
                try:
                    target.feed_line(buffer)
                except Exception:
                    pass

    def safe_original_write(self, text):
        try:
            self._original_out.write(text)
            self._original_out.flush()
        except Exception:
            pass
