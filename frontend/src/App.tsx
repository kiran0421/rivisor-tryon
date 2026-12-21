import { useCallback, useEffect, useRef, useState } from "react";
import { api, Bootstrap, Garment, url, wsUrl } from "./api";

type Phase = "booting" | "camera" | "connecting" | "live" | "ended" | "error";
const MAX_FPS = 15;
const label = (c: string) => c.replace(/_/g, " ").replace(/\b\w/g, (m) => m.toUpperCase());

// Exchange the one-time code once, then strip it from the address bar.
const bootPromise: Promise<Bootstrap> = (() => {
  const params = new URLSearchParams(location.search);
  const code = params.get("code");
  if (code) {
    params.delete("code");
    const q = params.toString();
    history.replaceState(null, "", location.pathname + (q ? `?${q}` : "") + location.hash);
  }
  if (!code) return Promise.reject(new Error("Please open the try-on from the store's website."));
  return api<Bootstrap>("api/bootstrap", null, { method: "POST", body: JSON.stringify({ code }) });
})();

export default function App() {
  const [phase, setPhase] = useState<Phase>("booting");
  const [error, setError] = useState("");
  const [boot, setBoot] = useState<Bootstrap | null>(null);
  const [garments, setGarments] = useState<Garment[]>([]);
  const [total, setTotal] = useState(0);
  const [categories, setCategories] = useState<string[]>([]);
  const [category, setCategory] = useState("");
  const [selected, setSelected] = useState<string | null>(null);
  const [switching, setSwitching] = useState(false);
  const [outSrc, setOutSrc] = useState("");
  const [fps, setFps] = useState(0);
  const [remaining, setRemaining] = useState(0);

  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const loopRef = useRef<number>(0);
  const token = boot?.session_token ?? null;

  const stopMedia = useCallback(() => {
    cancelAnimationFrame(loopRef.current);
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
    if (videoRef.current) videoRef.current.srcObject = null;
    wsRef.current?.close();
    wsRef.current = null;
  }, []);

  const fail = useCallback((msg: string, end = false) => {
    stopMedia();
    setError(msg);
    setPhase(end ? "ended" : "error");
  }, [stopMedia]);

  // 1) bootstrap
  useEffect(() => {
    bootPromise.then((b) => {
      setBoot(b);
      setSelected(b.garment?.id ?? null);
      setRemaining(b.expires_in);
      setPhase("camera");
    }, (e) => fail(e.message));
  }, [fail]);

  // countdown
  useEffect(() => {
    if (!boot || phase === "ended" || phase === "error") return;
    const t = setInterval(() => setRemaining((r) => Math.max(0, r - 1)), 1000);
    return () => clearInterval(t);
  }, [boot, phase]);

  // 2) catalogue
  useEffect(() => {
    if (!token) return;
    const q = new URLSearchParams({ limit: "24", offset: "0", ...(category ? { category } : {}) });
    api<{ items: Garment[]; total: number; categories: string[] }>(`api/catalogue?${q}`, token)
      .then((r) => { setGarments(r.items); setTotal(r.total); setCategories(r.categories); })
      .catch((e) => setError(e.message));
  }, [token, category]);

  const loadMore = () => {
    const q = new URLSearchParams({ limit: "24", offset: String(garments.length), ...(category ? { category } : {}) });
    api<{ items: Garment[] }>(`api/catalogue?${q}`, token).then((r) => setGarments((g) => [...g, ...r.items]));
  };

  // 3) camera, then 4) media socket
  useEffect(() => {
    if (phase !== "camera" || !token) return;
    let cancelled = false;
    (async () => {
      let stream: MediaStream;
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 }, frameRate: { ideal: 30 } },
          audio: false,
        });
      } catch (e: any) {
        const denied = e?.name === "NotAllowedError" || e?.name === "SecurityError";
        fail(denied ? "Camera permission was denied. Allow camera access in your browser settings and reopen the try-on."
          : e?.name === "NotFoundError" ? "No camera was found on this device." : `Camera error: ${e?.message || e}`);
        return;
      }
      if (cancelled) { stream.getTracks().forEach((t) => t.stop()); return; }
      streamRef.current = stream;
      const v = videoRef.current!;
      v.srcObject = stream;
      await v.play().catch(() => {});
      setPhase("connecting");
      connect();
    })();
    return () => { cancelled = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase, token]);

  const connect = () => {
    const ws = new WebSocket(wsUrl("ws"));
    ws.binaryType = "blob";
    wsRef.current = ws;
    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d")!;
    let inflight = false, lastSent = 0, frames = 0, fpsT = performance.now(), prevUrl = "";

    const tick = () => {
      loopRef.current = requestAnimationFrame(tick);
      const v = videoRef.current;
      const now = performance.now();
      if (!v || inflight || ws.readyState !== WebSocket.OPEN || v.readyState < 2 || now - lastSent < 1000 / MAX_FPS) return;
      canvas.width = v.videoWidth; canvas.height = v.videoHeight;
      ctx.setTransform(-1, 0, 0, 1, canvas.width, 0); // mirror so output matches the selfie preview
      ctx.drawImage(v, 0, 0);
      inflight = true; lastSent = now;
      canvas.toBlob((b) => { if (b && ws.readyState === WebSocket.OPEN) ws.send(b); else inflight = false; }, "image/jpeg", 0.7);
    };

    ws.onopen = () => ws.send(JSON.stringify({ type: "auth", token }));
    ws.onmessage = (ev) => {
      if (ev.data instanceof Blob) {
        inflight = false;
        const u = URL.createObjectURL(ev.data);
        setOutSrc(u);
        if (prevUrl) URL.revokeObjectURL(prevUrl);
        prevUrl = u;
        frames++;
        const t = performance.now();
        if (t - fpsT > 1000) { setFps(Math.round((frames * 1000) / (t - fpsT))); frames = 0; fpsT = t; }
        return;
      }
      const m = JSON.parse(ev.data);
      if (m.type === "ready") { setPhase("live"); tick(); }
      else if (m.type === "garment") setSwitching(m.state === "loading");
      else if (m.type === "expired") fail("Your try-on session has expired.", true);
      else if (m.type === "terminated") fail("This try-on session was ended.", true);
      else if (m.type === "error") setError(m.error);
    };
    ws.onclose = (ev) => {
      if (ev.code !== 1000 && ev.code !== 1005 && wsRef.current === ws) fail("Connection to the try-on service was lost.");
    };
  };

  const select = (g: Garment) => {
    setSelected(g.id);
    setSwitching(true);
    setError("");
    wsRef.current?.send(JSON.stringify({ type: "select", garment_id: g.id }));
  };

  const close = async () => {
    stopMedia();
    setPhase("ended");
    if (token) await api("api/end", token, { method: "POST" }).catch(() => {});
  };

  // Closing the tab drops the socket; the server then marks the session completed.
  useEffect(() => () => stopMedia(), [stopMedia]);

  const current = garments.find((g) => g.id === selected) ?? (boot?.garment?.id === selected ? boot?.garment : null);
  const mmss = `${Math.floor(remaining / 60)}:${String(remaining % 60).padStart(2, "0")}`;

  if (phase === "ended" || (phase === "error" && !boot)) {
    return (
      <div className="ended">
        <h1>{phase === "ended" ? "Try-on closed" : "Try-on unavailable"}</h1>
        <p>{error || "Your camera has been turned off. You can close this tab."}</p>
      </div>
    );
  }

  return (
    <div className="app">
      <header>
        <strong>{boot?.merchant_name ?? "…"}</strong> <span className="muted">Virtual Try-On</span>
        <span className="spacer" />
        {boot && <span className="pill">Session {mmss}</span>}
        <button className="close" onClick={close}>Close</button>
      </header>
      {error && <div className="banner">{error}</div>}
      <main>
        <section className="panel">
          <h2>You</h2>
          <div className="stage">
            <video ref={videoRef} className="mirror" playsInline muted autoPlay />
            {phase === "camera" && <div className="overlay">Waiting for camera permission…</div>}
            {phase === "error" && <div className="overlay">Camera unavailable</div>}
          </div>
        </section>
        <section className="panel">
          <h2>Try-on {phase === "live" && <span className="muted small">{fps} fps</span>}</h2>
          <div className="stage">
            {outSrc && <img src={outSrc} alt="Try-on preview" />}
            {phase !== "live" && phase !== "error" && <div className="overlay">Connecting…</div>}
            {phase === "live" && !selected && <div className="overlay hint">Pick a garment to try on →</div>}
            {switching && <div className="overlay">Loading {current?.name ?? "garment"}…</div>}
          </div>
          {current && <p className="caption">{current.name} · {label(current.category)}</p>}
        </section>
        <section className="panel catalogue">
          <h2>Catalogue <span className="muted small">{total} items</span></h2>
          <div className="chips">
            <button className={!category ? "on" : ""} onClick={() => setCategory("")}>All</button>
            {categories.map((c) => (
              <button key={c} className={category === c ? "on" : ""} onClick={() => setCategory(c)}>{label(c)}</button>
            ))}
          </div>
          <div className="grid">
            {garments.map((g) => (
              <button key={g.id} className={`card ${selected === g.id ? "on" : ""}`} onClick={() => select(g)}
                      disabled={phase !== "live" || switching}>
                <img src={url(g.image_url)} alt="" loading="lazy" />
                <span className="name">{g.name}</span>
                <span className="muted small">{label(g.category)}{g.sizes.length ? ` · ${g.sizes.join("/")}` : ""}</span>
              </button>
            ))}
          </div>
          {garments.length < total && <button className="more" onClick={loadMore}>Load more</button>}
        </section>
      </main>
    </div>
  );
}
