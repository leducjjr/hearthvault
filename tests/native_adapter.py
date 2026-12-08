"""Lets the test backends (which speak the OpenAI-style chat) also answer Ollama's native /api/chat, the way
Hearthvault talks to Ollama backends: requests are turned into the OpenAI shape, and the streamed answer back
into Ollama's lines."""
import json


def to_openai(body):
    """A native /api/chat request in the OpenAI shape (pictures as image_url parts, arguments as text)."""
    msgs = []
    for m in body.get("messages") or []:
        o = {"role": m["role"], "content": m.get("content", "")}
        if m.get("images"):
            o["content"] = [{"type": "text", "text": m.get("content", "")}] + [
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + i}} for i in m["images"]]
        if m.get("tool_calls"):
            o["tool_calls"] = [{"id": f"c{i}", "type": "function", "function": {
                "name": c["function"]["name"], "arguments": json.dumps(c["function"].get("arguments") or {})}}
                for i, c in enumerate(m["tool_calls"])]
        if m["role"] == "tool":
            o["tool_name"] = m.get("tool_name", "")
        msgs.append(o)
    out = {k: v for k, v in body.items() if k not in ("messages", "options", "think")}
    out["messages"] = msgs
    out["native"] = True
    out["options"] = body.get("options") or {}
    if body.get("think") is False:
        out["reasoning_effort"] = "none"
    return out


class NativeWriter:
    """Takes OpenAI-style stream chunks and writes Ollama's native lines; tool-call pieces are joined first."""

    def __init__(self, wfile, model):
        self.wfile, self.model, self.calls, self.usage, self.finish = wfile, model, {}, None, ""

    def _line(self, obj):
        self.wfile.write((json.dumps(obj) + "\n").encode())
        self.wfile.flush()

    def chunk(self, obj):
        if obj.get("usage"):
            self.usage = obj["usage"]
        for choice in obj.get("choices") or []:
            d = choice.get("delta") or {}
            if choice.get("finish_reason"):
                self.finish = choice["finish_reason"]
            msg = {"role": "assistant", "content": d.get("content") or ""}
            if d.get("reasoning") or d.get("reasoning_content"):
                msg["thinking"] = d.get("reasoning") or d.get("reasoning_content")
            for tc in d.get("tool_calls") or []:
                c = self.calls.setdefault(tc.get("index", len(self.calls)), {"name": "", "arguments": ""})
                fn = tc.get("function") or {}
                c["name"] = fn.get("name") or c["name"]
                args = fn.get("arguments")
                c["arguments"] += json.dumps(args) if isinstance(args, dict) else (args or "")
            if msg["content"] or msg.get("thinking"):
                self._line({"model": self.model, "message": msg, "done": False})

    def done(self):
        if self.calls:
            self._line({"model": self.model, "done": False, "message": {"role": "assistant", "content": "", "tool_calls": [
                {"function": {"name": c["name"], "arguments": json.loads(c["arguments"] or "{}")}}
                for _, c in sorted(self.calls.items())]}})
        u = self.usage or {}
        self._line({"model": self.model, "done": True, "message": {"role": "assistant", "content": ""},
                    **({"done_reason": self.finish} if self.finish else {}),
                    "prompt_eval_count": u.get("prompt_tokens", 0), "eval_count": u.get("completion_tokens", 0)})
