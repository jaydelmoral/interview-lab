"""APPLICATION: code assist for the editor (specs 0008 and 0009). Checks what the page sends and hands it to the CodeAssist port.

The text only travels to a local analyser; nothing is stored or logged here, and nothing is ever run."""
from __future__ import annotations

import re

from .errors import InvalidRequest

OPS = ("complete", "signature", "hover", "diagnostics")      # diagnostics = the compiler's errors for the whole file: it has no cursor
FILE_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,60}\.java$")
MAX_FILES = 8


def utf16_len(text: str) -> int:
    """The editor counts positions in UTF-16 units (JavaScript, and Java too): an emoji is two."""
    return len(text.encode("utf-16-le")) // 2


class AssistService:
    def __init__(self, port, max_file_bytes: int):
        self.port, self.max_file_bytes = port, max_file_bytes

    def analyze(self, body) -> dict:
        request = self._validate(body)                          # the same answer whether or not the service is on
        if not self.port.available():
            return {"available": False}
        return {"available": True, **self.port.analyze(request)}

    def _validate(self, body) -> dict:
        if not isinstance(body, dict):
            raise InvalidRequest("a JSON object is expected")
        if body.get("op") not in OPS:
            raise InvalidRequest("op must be one of " + ", ".join(OPS))
        if body.get("language") != "java":
            raise InvalidRequest("only java is served")
        files = body.get("files")
        if not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES:
            raise InvalidRequest(f"files must be a list of 1 to {MAX_FILES} items")
        clean, texts = [], {}
        for f in files:
            if not isinstance(f, dict) or not isinstance(f.get("name"), str) or not FILE_NAME.match(f["name"]) or not isinstance(f.get("text"), str):
                raise InvalidRequest("each file needs a name like Name.java and a text")
            if f["name"] in texts:
                raise InvalidRequest("file names must be different")
            try:
                size = len(f["text"].encode("utf-8"))
            except UnicodeEncodeError:
                raise InvalidRequest("the text is not valid unicode")
            if size > self.max_file_bytes:
                raise InvalidRequest(f"{f['name']} is larger than {self.max_file_bytes} bytes")
            texts[f["name"]] = f["text"]
            clean.append({"name": f["name"], "text": f["text"]})
        name, offset = body.get("file"), body.get("offset")
        if name not in texts:
            raise InvalidRequest("file must be one of the files sent")
        if body["op"] == "diagnostics" and offset is None:
            offset = 0
        if type(offset) is not int or not 0 <= offset <= utf16_len(texts[name]):
            raise InvalidRequest("offset is outside the text")
        return {"op": body["op"], "files": clean, "file": name, "offset": offset}
