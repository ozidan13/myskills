# Blueprint 3D Isometric Stage & `trace` Mechanic Guide (v3.0)

Bring abstract architecture, requests, pipelines, event loops, and protocols to life using **zero-WebGL, pure inline isometric 3D SVG** synchronized with an auto-generated **Sequence Swimlane**, **Live Flow Trace**, **Forensic Deep Inspector**, and **Coding Lab `codeLine` spotlight** — all narrated in natural Egyptian Arabic («كابتن كود») with English technical terms (`<bdi>`).

---

## 1. When to Add `docs[].scene`

Use a `scene` whenever a concept involves **movement, order, architecture, or hidden layers**:
- **MERN / Backend**: React → Express → Middleware/JWT → MongoDB → Response; REST / GraphQL; CORS preflight.
- **JavaScript**: Call Stack ↔ Web APIs ↔ Microtask/Callback Queue ↔ Event Loop; `async/await` & Promises.
- **Browser / HTML / CSS**: URL → DNS → HTML parse → DOM + CSSOM → Render Tree → Paint.
- **Databases / SQL**: Query Parser → Planner → Index Scan → Result Set; Transactions / Caching (Redis).
- **Networking & Security**: HTTP/HTTPS, TLS Handshake, DNS, TCP 3-Way Handshake, WebSockets, OAuth/JWT.

Keep static prose + Coding Lab alone for pure syntax/tag reference tabs — never force a 3D scene where it doesn't clarify a flow.

---

## 2. Minimal `docs[].scene` JSON Contract

```json
"scene": {
  "title": "رحلة الطلب في تطبيق MERN",
  "nodes": [
    { "id": "client", "icon": "browser", "label": "React App", "sub": ":5173" },
    { "id": "api", "icon": "api", "label": "Express API", "sub": ":5000" },
    { "id": "auth", "icon": "shield", "label": "JWT Guard", "sub": "verify()" },
    { "id": "db", "icon": "db", "label": "MongoDB", "sub": "orders" }
  ],
  "links": [
    { "from": "client", "to": "api", "label": "HTTPS" },
    { "from": "api", "to": "auth" },
    { "from": "api", "to": "db", "label": "Mongoose" }
  ],
  "steps": [
    {
      "title": "إرسال الطلب من المتصفح",
      "say": "الـ <bdi>React</bdi> بيبعت <bdi>POST request</bdi> على <bdi>/api/orders</bdi> ومعاه الـ <bdi>JWT token</bdi>.",
      "from": "client",
      "to": "api",
      "tone": "amber",
      "packet": "POST /api/orders",
      "lock": true,
      "badge": { "node": "client", "text": "fetch('/api/orders')" },
      "codeLine": 2,
      "facts": [["METHOD", "POST"], ["AUTH", "Bearer JWT"]],
      "inspect": {
        "summary": "HTTP POST Request",
        "segments": [
          { "name": "Request Line", "bytes": 28, "tone": "amber" },
          { "name": "Headers + JWT", "bytes": 184, "tone": "accent" },
          { "name": "JSON Body", "bytes": 62, "tone": "ok" }
        ],
        "layers": [
          { "name": "HEADERS", "tone": "accent", "fields": [["Authorization", "Bearer eyJhbG..."], ["Content-Type", "application/json"]] },
          { "name": "JSON BODY", "tone": "ok", "fields": [["item", "\"Espresso\""], ["qty", "2"]] }
        ],
        "raw": "POST /api/orders HTTP/1.1\nAuthorization: Bearer eyJhbG...\n\n{\"item\":\"Espresso\",\"qty\":2}",
        "note": "خد بالك: الـ Token بيتبعت في الـ Header مش في الـ URL عشان ميتسجلش في الـ logs."
      }
    }
  ]
}
```

### Smart Defaults (Keep JSON Lean)
- **`nodes[].x` and `y` are optional**: Omit them to let the engine auto-layout 2–7 nodes cleanly on the `740×385` isometric blueprint grid. Provide explicit `x` (`85..655`) and `y` (`90..315`) only when you want custom spatial geometry.
- **`links[]` is optional**: If omitted, the engine auto-generates links from every unique `from ↔ to` pair in `steps[]`.
- **Internal processing step**: Set `from === to` (e.g. `from: "auth", to: "auth"`) to animate a self-loop orbit + pulse on that single node.
- **Semantic `tone` values**: `"accent"` (primary/info), `"amber"` (request/warning/check), `"ok"` (success/response/secure), `"bad"` (error/blocked/401/403), `"violet"` (async/stream/database/event).
- **Camera `focus` (optional)**: Defaults to smoothly framing `[from, to]`. Set `"focus": "all"` on an overview/summary beat to pull back and show the full architecture.
- **`codeLine` (optional)**: Single 1-based line number (`4`) or inclusive range (`[4, 6]`) — highlights those exact lines in the tab's `.coding-lab` right underneath the 3D stage in real time!

---

## 3. Built-in 12 Isometric 3D Icon Catalog

| `icon` | Visual | Best Used For |
| :--- | :--- | :--- |
| `browser` | Isometric laptop with browser bar | Frontend, React, HTML/CSS, Client Browser |
| `client` | Isometric user terminal | Mobile App, CLI, End User, Peer B |
| `router` | Isometric router with antennas | NAT, Gateway, Load Balancer, Reverse Proxy |
| `server` | Isometric 3D server rack | Node/Express Server, Web Server, Origin |
| `db` | Isometric 3D database cylinder | MongoDB, PostgreSQL, SQL, Storage |
| `api` | Isometric hexagonal prism | REST API, GraphQL, Middleware, Endpoint |
| `cloud` | Isometric wireframe cloud | Internet, DNS, CDN, Third-Party Cloud |
| `shield` | Isometric faceted shield | JWT/Auth Guard, TLS/SSL, CORS, Firewall |
| `cache` | Isometric stacked memory slabs | Redis, Browser Cache, RAM, State Store |
| `queue` | Isometric conveyor + queued blocks | Event Queue, Microtasks, Kafka, Message Broker |
| `dom` | Isometric stacked UI/DOM planes | DOM Tree, Virtual DOM, CSS Render Tree |
| `worker` | Isometric compute cube | JS Event Loop, Call Stack, Web Worker, CPU |

---

## 4. Forensic Deep Inspector Patterns (`step.inspect`)

Attach `inspect` to the 1–3 most instructive steps per scene (never bloat every trivial step):
- **HTTP / MERN API**: `segments`: Request Line / Headers / JSON Body → `layers`: `HTTP`, `HEADERS`, `PAYLOAD` → `raw`: real HTTP wire snippet.
- **MongoDB / SQL**: `segments`: Query / Index / Projection → `layers`: `FILTER`, `INDEX PLAN`, `RESULT` → `raw`: aggregation pipeline or SQL query.
- **JS Event Loop**: `segments`: Call Stack / Microtasks / Macrotasks → `layers`: `STACK`, `QUEUE`, `CONSOLE` → `raw`: console trace.
- **Networking / TLS**: `segments`: Ethernet / IPv4 / TCP / App → `layers`: header fields → `raw`: wire frame / headers.

---

## 5. Interactive 3D Mechanic — `trace` («تتبّع المسار 3D»)

Use `trace` in `stages[]` so learners actively predict where a request, token, event, or query goes next by clicking the target 3D node directly on the blueprint:

```json
{
  "id": "s-trace-jwt",
  "type": "trace",
  "prompt": "الـ React بعت طلب محمي بـ JWT — أول محطة الـ Express هيبعتلها الطلب عشان يتأكد من الهوية هي مين؟ اضغط على الـ Node الصح!",
  "from": "api",
  "answer": "auth",
  "packet": "jwt.verify()",
  "tone": "amber",
  "history": [{ "from": "client", "to": "api", "packet": "POST /orders", "tone": "accent" }],
  "nodes": [
    { "id": "client", "icon": "browser", "label": "React App", "why": "الطلب طلع من هنا ووصل خلاص للـ Express." },
    { "id": "api", "icon": "api", "label": "Express API", "why": "الطلب واقف هنا دلوقتي — اختار المحطة الجاية!" },
    { "id": "auth", "icon": "shield", "label": "JWT Guard", "why": "عاش! لازم الـ Middleware يفحص التوقيع قبل ما نقرب من الـ Database." },
    { "id": "db", "icon": "db", "label": "MongoDB", "why": "خطر أمني! مينفعش تفتح الـ Database قبل ما تتحقق من الـ JWT الأول." }
  ],
  "links": [
    { "from": "client", "to": "api" },
    { "from": "api", "to": "auth" },
    { "from": "api", "to": "db" }
  ],
  "hint": "قبل ما تلمس الـ Database، لازم «الأمن» يفحص الـ Token.",
  "why": "أي Route محمي لازم يعدّي على الـ Auth Middleware الأول قبل ما يكلم MongoDB."
}
```
