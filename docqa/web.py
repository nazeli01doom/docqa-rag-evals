"""Minimal web UI + JSON API for docqa, using only the standard library.

Run:  python -m docqa.web            -> http://127.0.0.1:8000
Deploy: set PORT (binds 0.0.0.0). Set ANTHROPIC_API_KEY to use Claude for answers.
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .pipeline import DocQA

QA = DocQA()
MAX_QUESTION_CHARS = 500
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>docqa - ask the documents</title>
<style>
:root{color-scheme:light dark;--bg:#fafaf9;--fg:#1c1917;--mut:#78716c;--card:#fff;--bd:#e7e5e4;--ac:#4f46e5}
@media(prefers-color-scheme:dark){:root{--bg:#0c0a09;--fg:#fafaf9;--mut:#a8a29e;--card:#1c1917;--bd:#292524;--ac:#818cf8}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:0 auto;padding:40px 20px}h1{font-size:26px;margin:0 0 4px}
.sub{color:var(--mut);margin:0 0 24px}form{display:flex;gap:8px}
input{flex:1;padding:12px 14px;font:inherit;border:1px solid var(--bd);border-radius:10px;background:var(--card);color:var(--fg)}
button{padding:12px 18px;font:inherit;font-weight:600;border:0;border-radius:10px;background:var(--ac);color:#fff;cursor:pointer}
button:disabled{opacity:.6;cursor:wait}input:focus-visible,button:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 24px}
.chip{background:var(--card);color:var(--fg);border:1px solid var(--bd);font-weight:400;padding:6px 12px;border-radius:999px;font-size:14px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:18px;margin-top:8px}
.card h2{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);margin:0 0 8px}
.src{margin-top:14px;border-top:1px solid var(--bd);padding-top:12px;font-size:14px;color:var(--mut)}
.src b{color:var(--fg)}.idk{border-color:#d97706}.hint{color:var(--mut);font-size:13px;margin-top:28px}
</style></head><body><main>
<h1>docqa</h1><p class="sub">Ask a question. Answers come only from the documents, with sources. If the answer isn't there, it says so.</p>
<form id="f"><input id="q" maxlength="500" placeholder="e.g. What is the Model Context Protocol?" aria-label="Question" autofocus required>
<button id="b">Ask</button></form>
<div class="chips" id="chips"></div><div id="out" aria-live="polite"></div>
<p class="hint">Retrieval: BM25 &middot; <a href="https://github.com/nazeli01doom/docqa-rag-evals" style="color:inherit">source &amp; evals on GitHub</a></p>
</main><script>
const $=id=>document.getElementById(id),out=$("out");
["What does RAG mean?","What guardrails do agents need?","What happened with the Air Canada chatbot?","What is the capital of France?"].forEach(t=>{
 const c=document.createElement("button");c.type="button";c.className="chip";c.textContent=t;c.onclick=()=>{$("q").value=t;ask()};$("chips").append(c)});
$("f").onsubmit=e=>{e.preventDefault();ask()};
function el(tag,cls,txt){const n=document.createElement(tag);if(cls)n.className=cls;if(txt!==undefined)n.textContent=txt;return n}
async function ask(){
 const q=$("q").value.trim();if(!q)return;$("b").disabled=true;out.replaceChildren(el("p","sub","Searching…"));
 try{const r=await fetch("/api/ask?q="+encodeURIComponent(q));const d=await r.json();
  if(!r.ok)throw new Error(d.error||"Request failed");
  const idk=d.sources.length===0,card=el("div","card"+(idk?" idk":""));
  card.append(el("h2","",idk?"Not in the documents":"Answer"),el("div","",d.answer));
  if(!idk){const s=el("div","src");s.append(el("b","","Sources"));d.sources.forEach((x,i)=>s.append(el("div","","["+(i+1)+"] "+x.source+" (chunk "+x.chunk+")")));card.append(s)}
  out.replaceChildren(card)}
 catch(err){out.replaceChildren(el("p","sub","Error: "+err.message))}
 $("b").disabled=false}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        from urllib.parse import parse_qs, urlparse
        url = urlparse(self.path)
        if url.path == "/":
            return self._send(200, PAGE.encode(), "text/html; charset=utf-8")
        if url.path == "/healthz":
            return self._send(200, b"ok", "text/plain")
        if url.path == "/api/ask":
            q = (parse_qs(url.query).get("q") or [""])[0].strip()
            if not q or len(q) > MAX_QUESTION_CHARS:
                return self._send(400, json.dumps({"error": f"Question must be 1-{MAX_QUESTION_CHARS} characters"}).encode(), "application/json")
            res = QA.ask(q)
            payload = {"question": q, "answer": res.answer,
                       "sources": [{"source": c.source, "chunk": c.index} for c in res.sources]}
            return self._send(200, json.dumps(payload).encode(), "application/json")
        self._send(404, b"not found", "text/plain")

    def log_message(self, fmt, *args):  # quiet logs; never log question text
        pass


def main() -> None:
    env_port = os.environ.get("PORT", "").strip()  # empty counts as unset
    port = int(env_port or 8000)
    host = "0.0.0.0" if env_port else "127.0.0.1"
    print(f"docqa web UI on http://{host}:{port}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
