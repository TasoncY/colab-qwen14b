"""Colab 上的 Qwen2.5:14B 网页聊天入口（Gradio，带公开分享链接）。"""
import json

import gradio as gr
import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:14b"
LOG = "/tmp/gradio-payload.log"


def to_text(c):
    """把 Gradio 6 可能给的各种 content 形式统一成纯文本。"""
    if isinstance(c, str):
        return c
    if isinstance(c, dict):
        if "text" in c:
            return str(c["text"])
        return json.dumps(c, ensure_ascii=False)
    if isinstance(c, list):
        parts = []
        for p in c:
            if isinstance(p, str):
                parts.append(p)
            elif isinstance(p, dict):
                parts.append(str(p.get("text", p.get("content", ""))))
            else:
                parts.append(str(p))
        return "".join(parts)
    return "" if c is None else str(c)


def log(*a):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(" ".join(str(x) for x in a) + "\n")
    except Exception:
        pass


def chat(message, history):
    msgs = []
    for h in (history or []):
        if isinstance(h, dict) and "role" in h:
            msgs.append({"role": h["role"], "content": to_text(h.get("content", ""))})
        elif isinstance(h, (list, tuple)) and len(h) == 2:
            msgs.append({"role": "user", "content": to_text(h[0])})
            msgs.append({"role": "assistant", "content": to_text(h[1])})
    msgs.append({"role": "user", "content": to_text(message)})
    log("REQ msgs:", json.dumps(msgs, ensure_ascii=False)[:2000])
    try:
        r = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "messages": msgs, "stream": True},
            stream=True,
            timeout=600,
        )
    except Exception as e:
        log("ERR connect:", e)
        yield f"(连不上本机 Ollama：{e})"
        return
    log("RESP status:", r.status_code)
    out = ""
    for line in r.iter_lines():
        if not line:
            continue
        try:
            d = json.loads(line.decode("utf-8"))
        except Exception:
            continue
        if "error" in d:
            log("RESP error:", d["error"])
            yield f"(Ollama 报错：{d['error']})"
            return
        out += d.get("message", {}).get("content", "")
        yield out
    if not out:
        body = ""
        try:
            body = r.text[:300]
        except Exception:
            pass
        log("EMPTY status:", r.status_code, "body:", body)
        yield f"(没有收到回答，HTTP {r.status_code}：{body})"


demo = gr.ChatInterface(
    chat,
    title="Qwen2.5 14B（Colab 免费 T4）",
    description="临时会话：Colab 断开链接就失效，模型在断开后要重新拉。",
)
demo.launch(server_name="127.0.0.1", server_port=7860, share=True)
