"use client";

import { useState, useEffect } from "react";

const API = "http://localhost:8000";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

type PipelineStep =
  | "idle"
  | "boarding"
  | "board_ready"
  | "generating"
  | "video_ready"
  | "voicing"
  | "voice_ready"
  | "stitching"
  | "complete";

type Language = "en" | "zh";

interface Scene {
  scene_number: number;
  duration_sec: number;
  narrative_role: string;
  shot_type?: string;
  camera_movement?: string;
  emotional_intent?: string;
  transition_type?: string;
  voiceover: string;
  on_screen_text: string;
  visual_description: string;
  video_prompt: string;
  caption_text: string;
  image_index: number;
}

interface CharacterCard {
  persona_name: string;
  visual_identity: string;
  outfit: string;
  setting: string;
  brand_tone: string;
}

interface ReferenceImage {
  id: number;
  label: string;
  filename: string;
  path: string;
  url: string;
}

interface ClipRecord {
  scene_number: number;
  status: "cached" | "generated";
  image_index: number;
  caption_text: string;
  voiceover: string;
}

// ---------------------------------------------------------------------------
// Translations
// ---------------------------------------------------------------------------

const T = {
  en: {
    brand: "苗振老師",
    sub: "AI Studio",
    status_idle: "Ready",
    status_boarding: "Generating storyboard…",
    status_board_ready: "Storyboard ready",
    status_generating: "Generating clips…",
    status_video_ready: "Clips ready",
    status_voicing: "Generating voiceover…",
    status_voice_ready: "Voiceover ready",
    status_stitching: "Compiling…",
    status_complete: "Complete",
    script_label: "Teaching Script",
    script_ph: "Paste 苗振老師's teaching script here…",
    gen_board: "Generate Storyboard",
    regen_board: "Regenerate",
    gen_clips: "Generate Clips",
    gen_voice: "Generate Voiceover",
    compile: "Compile Video",
    download: "Download MP4",
    working: "Working…",
    pipeline: "Pipeline",
    step1: "Storyboard",
    step2: "Video Clips",
    step3: "Final Video",
    character: "Character",
    refs: "Reference Set",
    clips_label: "Clips",
    board_label: "Storyboard",
    scenes: "scenes",
    role_hook: "Hook",
    role_mistake: "Mistake",
    role_consequence: "Consequence",
    role_mechanism: "Mechanism",
    role_correction: "Correction",
    role_takeaway: "Takeaway",
    role_promo: "Course Promo",
    empty: "Paste a script to begin.",
    step_voice: "Voiceover",
    cached: "cached",
    generated: "new",
    shot_label: "Shot",
    cam_label: "Camera",
    intent_label: "Intent",
  },
  zh: {
    brand: "苗振老師",
    sub: "AI 工作室",
    status_idle: "就绪",
    status_boarding: "生成分镜中…",
    status_board_ready: "分镜已就绪",
    status_generating: "生成片段中…",
    status_video_ready: "片段已就绪",
    status_voicing: "生成配音中…",
    status_voice_ready: "配音已就緒",
    status_stitching: "合成中…",
    status_complete: "已完成",
    script_label: "教学脚本",
    script_ph: "在此貼上苗振老師的教學腳本…",
    gen_board: "生成分镜",
    regen_board: "重新生成",
    gen_clips: "生成片段",
    gen_voice: "生成配音",
    compile: "合成视频",
    download: "下载 MP4",
    working: "处理中…",
    pipeline: "生产管线",
    step1: "分镜",
    step2: "视频片段",
    step3: "最终视频",
    character: "角色设定",
    refs: "参考图组",
    clips_label: "片段",
    board_label: "分镜",
    scenes: "个场景",
    role_hook: "鉤子",
    role_mistake: "錯誤示範",
    role_consequence: "後果",
    role_mechanism: "機制",
    role_correction: "修正方法",
    role_takeaway: "收尾",
    role_promo: "課程推廣",
    empty: "貼上腳本開始生成。",
    step_voice: "配音",
    cached: "已缓存",
    generated: "新生成",
    shot_label: "景別",
    cam_label: "運鏡",
    intent_label: "情感意圖",
  },
};

// ---------------------------------------------------------------------------
// Shot / camera display labels
// ---------------------------------------------------------------------------

const SHOT_LABELS: Record<string, string> = {
  FS: "Full Shot",
  MS: "Medium Shot",
  MCU: "Med Close-Up",
  CU: "Close-Up",
  ECU: "Extreme CU",
  Insert: "Insert",
  POV: "POV",
};

const CAM_LABELS: Record<string, string> = {
  static: "Static",
  slow_dolly_in: "Dolly In",
  slow_dolly_out: "Dolly Out",
  pan: "Pan",
  tilt_up: "Tilt Up",
  tilt_down: "Tilt Down",
  tracking: "Tracking",
  handheld: "Handheld",
  orbit: "Orbit",
};

// ---------------------------------------------------------------------------
// Role colors
// ---------------------------------------------------------------------------

const ROLE_COLOR: Record<string, string> = {
  hook:          "#4ade80",
  mistake:       "#f87171",
  consequence:   "#f59e0b",
  mechanism:     "#60a5fa",
  correction:    "#a78bfa",
  takeaway:      "#4ade80",
  promo:         "#fb923c", // orange — warm, commercial energy
};

// ---------------------------------------------------------------------------
// Sub-components
// ---------------------------------------------------------------------------

function StatusDot({ active }: { active: boolean }) {
  return (
    <span
      className="pulse-dot"
      style={{
        display: "inline-block",
        width: 6,
        height: 6,
        borderRadius: "50%",
        background: active ? "var(--accent)" : "var(--text-muted)",
        flexShrink: 0,
      }}
    />
  );
}

function StepRow({
  num,
  label,
  done,
  loading,
  children,
}: {
  num: string;
  label: string;
  done: boolean;
  loading: boolean;
  children?: React.ReactNode;
}) {
  return (
    <div style={{ padding: "1rem 0", borderBottom: "1px solid var(--border)" }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: children ? "0.75rem" : 0 }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.6rem" }}>
          <span className="step-num">{num}</span>
          <span style={{ fontSize: "0.78rem", fontWeight: 500, color: "var(--text-primary)" }}>{label}</span>
        </div>
        <span style={{ fontSize: "0.65rem", fontWeight: 600, color: loading ? "var(--accent)" : done ? "var(--accent)" : "var(--text-muted)", letterSpacing: "0.06em" }}>
          {loading ? "●" : done ? "✓" : "—"}
        </span>
      </div>
      {children}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Page
// ---------------------------------------------------------------------------

export default function Page() {
  const [step, setStep]           = useState<PipelineStep>("idle");
  const [script, setScript]       = useState("");
  const [references, setReferences] = useState<ReferenceImage[]>([]);
  const [storyboard, setStoryboard] = useState<Scene[] | null>(null);
  const [character, setCharacter] = useState<CharacterCard | null>(null);
  const [clips, setClips]         = useState<ClipRecord[]>([]);
  const [error, setError]         = useState<string | null>(null);
  const [lang, setLang]           = useState<Language>("zh");
  const [styleRef, setStyleRef]   = useState("");
  const [isEditing, setIsEditing] = useState(false);
  const [editBoard, setEditBoard] = useState<Scene[] | null>(null);
  const [subPosition, setSubPosition] = useState<"top" | "center" | "bottom">("bottom");
  const [subFontSize, setSubFontSize] = useState(38);
  const [regenLoading, setRegenLoading] = useState<number | null>(null);
  const [ytUrl, setYtUrl]         = useState("");
  const [ytLoading, setYtLoading] = useState(false);
  const [hasVoiceover, setHasVoiceover] = useState(false);
  const [videoMode, setVideoMode] = useState<"short" | "long">("short");

  const t = T[lang];
  const startEditing = () => {
    setEditBoard(JSON.parse(JSON.stringify(storyboard)));
    setIsEditing(false); // will be set to true next line
    setIsEditing(true);
  };

  const saveEditing = async () => {
    if (!editBoard) return;
    try {
      const res = await fetch(`${API}/pipeline/storyboard/edit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenes: editBoard }),
      });
      if (res.ok) {
        setStoryboard(editBoard);
        setIsEditing(false);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const isLoading = ["boarding", "generating", "voicing", "stitching"].includes(step);

  useEffect(() => {
    fetch(`${API}/pipeline/status`)
      .then((r) => r.json())
      .then((s) => {
        if (s.character_card_data) setCharacter(s.character_card_data);
        if (s.storyboard_data)     setStoryboard(s.storyboard_data);
        if (s.input_script_text)   setScript(s.input_script_text);
        if (Array.isArray(s.reference_images)) setReferences(s.reference_images);
        if (Array.isArray(s.manifest_clips))   setClips(s.manifest_clips);
        if (s.voiceover)           setHasVoiceover(true);
        if (s.final_video)         setStep("complete");
        else if (s.video_manifest && s.voiceover) setStep("voice_ready");
        else if (s.video_manifest) setStep("video_ready");
        else if (s.storyboard)     setStep("board_ready");
      })
      .catch(() => {});
  }, []);

  async function runStoryboard() {
    if (!script.trim()) { setError("Paste a teaching script first."); return; }
    setStep("boarding"); setError(null);
    const fd = new FormData();
    fd.append("script", script.trim());
    fd.append("mode", videoMode);
    if (styleRef.trim()) fd.append("style_reference", styleRef.trim());
    try {
      const res  = await fetch(`${API}/pipeline/storyboard`, { method: "POST", body: fd });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail ?? res.statusText);
      setStoryboard(data.scenes);
      setCharacter(data.character_card);
      setReferences(data.reference_images ?? []);
      setClips([]);
      setStep("board_ready");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
      setStep("idle");
    }
  }

  async function runVideo() {
    setStep("generating"); setError(null);
    try {
      const res  = await fetch(`${API}/pipeline/video`, { method: "POST" });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail ?? res.statusText);
      setClips(data.clips ?? []);
      setStep("video_ready");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
      setStep("board_ready");
    }
  }

  async function runStitch() {
    setStep("stitching"); setError(null);
    try {
      const res  = await fetch(`${API}/pipeline/stitch`, { method: "POST" });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail ?? res.statusText);
      setStep("complete");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
      setStep("video_ready");
    }
  }

  async function clearProject() {
    if (!confirm(lang === "zh" ? "確定要清除所有內容並開始新專案？" : "Clear all content and start a new project?")) return;
    await fetch(`${API}/pipeline/clear`, { method: "POST" }).catch(() => {});
    setStep("idle");
    setScript("");
    setStyleRef("");
    setStoryboard(null);
    setCharacter(null);
    setReferences([]);
    setClips([]);
    setHasVoiceover(false);
    setError(null);
  }

  async function runVoice() {
    setStep("voicing"); setError(null);
    try {
      const fd = new FormData();
      fd.append("voice", "onyx");
      const res  = await fetch(`${API}/pipeline/voiceover`, { method: "POST", body: fd });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail ?? res.statusText);
      setHasVoiceover(true);
      setStep("voice_ready");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
      setStep("video_ready");
    }
  }

  async function saveSubtitleConfig(pos: "top" | "center" | "bottom", size: number) {
    await fetch(`${API}/pipeline/subtitle-config`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ position: pos, font_size: size }),
    }).catch(() => {});
  }

  async function regenScene(sceneNumber: number) {
    setRegenLoading(sceneNumber);
    try {
      const res  = await fetch(`${API}/pipeline/video/scene/${sceneNumber}`, { method: "POST" });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail ?? res.statusText);
      setClips((prev) => {
        const filtered = prev.filter((c) => c.scene_number !== sceneNumber);
        return [...filtered, data.clip].sort((a, b) => a.scene_number - b.scene_number);
      });
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setRegenLoading(null);
    }
  }

  async function fetchYouTubeTranscript() {
    if (!ytUrl.trim()) return;
    setYtLoading(true);
    try {
      const fd = new FormData();
      fd.append("url", ytUrl.trim());
      const res  = await fetch(`${API}/tools/youtube-transcript`, { method: "POST", body: fd });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail ?? res.statusText);
      setStyleRef(data.transcript);
      setYtUrl("");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setYtLoading(false);
    }
  }

  const totalSec    = storyboard?.reduce((a, s) => a + s.duration_sec, 0) ?? 0;
  const cachedCount = clips.filter((c) => c.status === "cached").length;
  const newCount    = clips.filter((c) => c.status === "generated").length;
  const canGenerate = storyboard !== null && step !== "generating";

  return (
    <div style={{ minHeight: "100vh", background: "var(--bg-base)" }}>

      {/* ── Header ── */}
      <header style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "1.25rem 2.5rem",
        borderBottom: "1px solid var(--border)",
        position: "sticky",
        top: 0,
        background: "var(--bg-base)",
        zIndex: 50,
      }}>
        {/* Brand */}
        <div style={{ display: "flex", alignItems: "baseline", gap: "0.5rem" }}>
          <span style={{ fontSize: "0.82rem", fontWeight: 700, letterSpacing: "0.08em", color: "var(--text-primary)", textTransform: "uppercase" }}>
            {t.brand}
          </span>
          <span style={{ fontSize: "0.65rem", color: "var(--text-muted)", letterSpacing: "0.1em", textTransform: "uppercase" }}>
            {t.sub}
          </span>
        </div>

        {/* Center status */}
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
          <StatusDot active={isLoading} />
          <span style={{ fontSize: "0.68rem", color: "var(--text-secondary)", letterSpacing: "0.06em" }}>
            {t[`status_${step}` as keyof typeof t]}
          </span>
        </div>

        {/* Right: lang toggle + nav */}
        <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
          <a
            href="/projects"
            style={{
              fontSize: "0.78rem",
              fontWeight: 600,
              color: "var(--brand-blue)",
              textDecoration: "none",
              marginRight: "0.5rem"
            }}
          >
            {lang === "zh" ? "專案管理" : "Past Works"}
          </a>
          <div className="lang-toggle">
            <button className={lang === "en" ? "active" : ""} onClick={() => setLang("en")}>EN</button>
            <button className={lang === "zh" ? "active" : ""} onClick={() => setLang("zh")}>中文</button>
          </div>
          {(storyboard || script) && (
            <button
              onClick={clearProject}
              style={{
                fontSize: "0.78rem",
                fontWeight: 600,
                letterSpacing: "0.06em",
                color: "var(--text-secondary)",
                background: "transparent",
                border: "1px solid var(--border-active)",
                borderRadius: "999px",
                padding: "0.35rem 1rem",
                cursor: "pointer",
              }}
            >
              {lang === "zh" ? "新專案" : "New Project"}
            </button>
          )}
        </div>
      </header>

      {/* ── Hero title ── */}
      <div style={{ padding: "3rem 2.5rem 0" }}>
        <h1 className="display-xl" style={{ color: "var(--text-primary)" }}>
          {lang === "en" ? "Content\nStudio" : "内容\n工作室"}
        </h1>
      </div>

      {/* ── Main layout ── */}
      <main style={{
        display: "grid",
        gridTemplateColumns: "1fr 320px",
        gap: "1.5rem",
        padding: "2rem 2.5rem 4rem",
        maxWidth: 1280,
      }}>

        {/* ── LEFT COLUMN ── */}
        <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>

          {/* Error */}
          {error && (
            <div style={{
              padding: "0.85rem 1.25rem",
              background: "rgba(239,68,68,0.08)",
              border: "1px solid rgba(239,68,68,0.2)",
              borderRadius: "var(--radius-sm)",
              fontSize: "0.75rem",
              color: "#fca5a5",
              lineHeight: 1.6,
            }}>
              {error}
            </div>
          )}

          {/* Script input */}
          <div className="card" style={{ padding: 0, overflow: "hidden" }}>
            <div style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "0.9rem 1.5rem",
              borderBottom: "1px solid var(--border)",
            }}>
              <span className="label">{t.script_label}</span>
              {script.trim() && (
                <span style={{ fontSize: "0.62rem", color: "var(--text-muted)", letterSpacing: "0.06em" }}>
                  {script.trim().split(/\s+/).length} {lang === "zh" ? "字" : "words"}
                </span>
              )}
            </div>
            <textarea
              value={script}
              onChange={(e) => setScript(e.target.value)}
              placeholder={t.script_ph}
              style={{
                width: "100%",
                background: "transparent",
                color: "var(--text-primary)",
                fontSize: "0.85rem",
                resize: "none",
                padding: "1.25rem 1.5rem",
                minHeight: 180,
                lineHeight: 1.7,
                border: "none",
              }}
              rows={8}
            />
          </div>

          {/* Style reference (optional top-performing script) */}
          <div className="card" style={{ padding: 0, overflow: "hidden" }}>
            <div style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "0.9rem 1.5rem",
              borderBottom: "1px solid var(--border)",
            }}>
              <span className="label">
                {lang === "zh" ? "對標腳本（選填）" : "Style Reference (optional)"}
              </span>
              <span className="pill">
                {lang === "zh" ? "提升腳本品質" : "improves quality"}
              </span>
            </div>
            <textarea
              value={styleRef}
              onChange={(e) => setStyleRef(e.target.value)}
              placeholder={
                lang === "zh"
                  ? "貼上一個高觀看率的 Short 字幕或腳本，AI 會參照其鉤子結構與節奏來生成分鏡…"
                  : "Paste the transcript of a top-performing Short. The AI will match its hook, pacing, and language style…"
              }
              style={{
                width: "100%",
                background: "transparent",
                color: "var(--text-primary)",
                fontSize: "0.82rem",
                resize: "none",
                padding: "1.25rem 1.5rem",
                minHeight: 100,
                lineHeight: 1.7,
                border: "none",
              }}
              rows={4}
            />
            {/* YouTube auto-fill */}
            <div style={{ display: "flex", gap: "0.5rem", padding: "0.75rem 1.5rem", borderTop: "1px solid var(--border)" }}>
              <input
                value={ytUrl}
                onChange={(e) => setYtUrl(e.target.value)}
                placeholder={lang === "zh" ? "貼上 YouTube 網址自動抓取字幕…" : "Paste YouTube URL to auto-fetch transcript…"}
                style={{
                  flex: 1,
                  background: "var(--bg-elevated)",
                  color: "var(--text-primary)",
                  fontSize: "0.78rem",
                  padding: "0.4rem 0.75rem",
                  border: "1px solid var(--border)",
                  borderRadius: "var(--radius-sm)",
                }}
                onKeyDown={(e) => e.key === "Enter" && fetchYouTubeTranscript()}
              />
              <button
                className="btn-ghost"
                onClick={fetchYouTubeTranscript}
                disabled={ytLoading || !ytUrl.trim()}
                style={{ fontSize: "0.72rem", whiteSpace: "nowrap" }}
              >
                {ytLoading ? (lang === "zh" ? "抓取中…" : "Fetching…") : (lang === "zh" ? "抓取字幕" : "Fetch")}
              </button>
            </div>
          </div>

          {/* Storyboard scenes */}
          {storyboard ? (
            <div className="card" style={{ padding: 0, overflow: "hidden" }}>
              <div style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "0.9rem 1.5rem",
                borderBottom: "1px solid var(--border)",
              }}>
                <span className="label">{t.board_label}</span>
                <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
                  <span style={{ fontSize: "0.62rem", color: "var(--text-muted)" }}>
                    {storyboard.length} {t.scenes} · {totalSec}s
                  </span>
                  {isEditing ? (
                    <div style={{ display: "flex", gap: "0.5rem" }}>
                      <button className="btn-ghost" style={{ fontSize: "0.7rem", padding: "0.2rem 0.5rem" }} onClick={() => setIsEditing(false)}>Cancel</button>
                      <button className="btn-ghost" style={{ fontSize: "0.7rem", padding: "0.2rem 0.5rem", color: "var(--brand-blue)" }} onClick={saveEditing}>Save Edits</button>
                    </div>
                  ) : (
                    <button className="btn-ghost" style={{ fontSize: "0.7rem", padding: "0.2rem 0.5rem" }} onClick={startEditing}>Edit</button>
                  )}
                </div>
              </div>
              <div style={{ padding: "0 1.5rem" }}>
                {storyboard.map((scene, i) => {
                  const clip = clips.find((c) => c.scene_number === scene.scene_number);
                  const roleColor = ROLE_COLOR[scene.narrative_role] ?? "var(--text-secondary)";
                  return (
                    <div key={scene.scene_number} className="scene-row">
                      {/* Number */}
                      <span className="step-num" style={{ paddingTop: "0.1rem" }}>
                        {String(i + 1).padStart(2, "0")}
                      </span>
                      <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "0.35rem" }}>

                        {/* Role + meta pills */}
                        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", flexWrap: "wrap" }}>
                          <span style={{ fontSize: "0.65rem", fontWeight: 700, color: roleColor, letterSpacing: "0.06em", textTransform: "uppercase" }}>
                            {t[`role_${scene.narrative_role}` as keyof typeof t] ?? scene.narrative_role}
                          </span>
                          <span className="pill">{scene.duration_sec}s</span>
                          {scene.shot_type && (
                            <span className="pill" title={t.shot_label}>{SHOT_LABELS[scene.shot_type] ?? scene.shot_type}</span>
                          )}
                          {scene.camera_movement && (
                            <span className="pill" title={t.cam_label}>{CAM_LABELS[scene.camera_movement] ?? scene.camera_movement}</span>
                          )}
                          {scene.on_screen_text && (
                            <span className="pill">{scene.on_screen_text}</span>
                          )}
                          {clip && (
                            <span className={`pill ${clip.status === "generated" ? "active" : ""}`}>
                              {clip.status === "cached" ? t.cached : t.generated}
                            </span>
                          )}
                          {clip && !isEditing && (
                            <button
                              className="btn-ghost"
                              style={{ fontSize: "0.62rem", padding: "0.15rem 0.5rem", marginLeft: "auto" }}
                              disabled={regenLoading === scene.scene_number}
                              onClick={() => regenScene(scene.scene_number)}
                            >
                              {regenLoading === scene.scene_number
                                ? (lang === "zh" ? "生成中…" : "Generating…")
                                : (lang === "zh" ? "重新生成" : "Regen")}
                            </button>
                          )}
                        </div>
                        {isEditing && editBoard ? (
                          <>
                            {/* Shot type + camera movement row */}
                            <div style={{ display: "flex", gap: "0.5rem", marginTop: "0.2rem" }}>
                              <div style={{ flex: 1 }}>
                                <span style={{ fontSize: "0.62rem", color: "var(--text-muted)" }}>{t.shot_label}</span>
                                <select
                                  style={{ width: "100%", fontSize: "0.8rem", padding: "0.3rem 0.4rem", background: "var(--bg-elevated)", color: "var(--text-primary)", border: "1px solid var(--border)", borderRadius: "4px", marginTop: "0.15rem" }}
                                  value={editBoard[i].shot_type ?? ""}
                                  onChange={(e) => {
                                    const nb = [...editBoard];
                                    nb[i] = { ...nb[i], shot_type: e.target.value };
                                    setEditBoard(nb);
                                  }}
                                >
                                  {Object.entries(SHOT_LABELS).map(([k, v]) => (
                                    <option key={k} value={k}>{k} — {v}</option>
                                  ))}
                                </select>
                              </div>
                              <div style={{ flex: 1 }}>
                                <span style={{ fontSize: "0.62rem", color: "var(--text-muted)" }}>{t.cam_label}</span>
                                <select
                                  style={{ width: "100%", fontSize: "0.8rem", padding: "0.3rem 0.4rem", background: "var(--bg-elevated)", color: "var(--text-primary)", border: "1px solid var(--border)", borderRadius: "4px", marginTop: "0.15rem" }}
                                  value={editBoard[i].camera_movement ?? ""}
                                  onChange={(e) => {
                                    const nb = [...editBoard];
                                    nb[i] = { ...nb[i], camera_movement: e.target.value };
                                    setEditBoard(nb);
                                  }}
                                >
                                  {Object.entries(CAM_LABELS).map(([k, v]) => (
                                    <option key={k} value={k}>{v}</option>
                                  ))}
                                </select>
                              </div>
                            </div>
                            <span style={{ fontSize: "0.65rem", color: "var(--text-muted)", marginTop: "0.4rem" }}>{t.intent_label}</span>
                            <input
                              style={{ width: "100%", fontSize: "0.82rem", padding: "0.4rem 0.5rem", background: "var(--bg-elevated)", color: "var(--text-primary)", border: "1px solid var(--border)", borderRadius: "4px" }}
                              value={editBoard[i].emotional_intent ?? ""}
                              onChange={(e) => {
                                const nb = [...editBoard];
                                nb[i] = { ...nb[i], emotional_intent: e.target.value };
                                setEditBoard(nb);
                              }}
                              placeholder="What should the viewer feel?"
                            />
                            <span style={{ fontSize: "0.65rem", color: "var(--text-muted)", marginTop: "0.4rem" }}>Voiceover / Script:</span>
                            <textarea
                              style={{ width: "100%", fontSize: "0.85rem", padding: "0.5rem", background: "var(--bg-elevated)", color: "var(--text-primary)", border: "1px solid var(--border)", borderRadius: "4px" }}
                              value={editBoard[i].voiceover}
                              onChange={(e) => {
                                const nb = [...editBoard];
                                nb[i] = { ...nb[i], voiceover: e.target.value };
                                setEditBoard(nb);
                              }}
                              rows={2}
                            />
                            <span style={{ fontSize: "0.65rem", color: "var(--brand-blue)", marginTop: "0.2rem" }}>Video Subtitles (Caption Text):</span>
                            <textarea
                              style={{ width: "100%", fontSize: "0.85rem", padding: "0.5rem", background: "var(--bg-elevated)", color: "var(--text-primary)", border: "1px solid var(--border)", borderRadius: "4px" }}
                              value={editBoard[i].caption_text || ""}
                              onChange={(e) => {
                                const nb = [...editBoard];
                                nb[i] = { ...nb[i], caption_text: e.target.value };
                                setEditBoard(nb);
                              }}
                              rows={2}
                            />
                            <span style={{ fontSize: "0.65rem", color: "var(--brand-blue)", marginTop: "0.2rem" }}>Seedance Prompt:</span>
                            <textarea
                              style={{ width: "100%", fontSize: "0.75rem", padding: "0.5rem", background: "var(--bg-elevated)", color: "var(--brand-blue)", border: "1px solid var(--border)", borderRadius: "4px" }}
                              value={editBoard[i].video_prompt}
                              onChange={(e) => {
                                const nb = [...editBoard];
                                nb[i] = { ...nb[i], video_prompt: e.target.value };
                                setEditBoard(nb);
                              }}
                              rows={3}
                            />
                          </>
                        ) : (
                          <>
                            {scene.emotional_intent && (
                              <p style={{ fontSize: "0.72rem", color: "var(--text-muted)", lineHeight: 1.5, fontStyle: "italic", marginTop: "0.1rem" }}>
                                <strong style={{ fontStyle: "normal", marginRight: "0.3rem" }}>{t.intent_label}:</strong>
                                {scene.emotional_intent}
                              </p>
                            )}
                            <p style={{ fontSize: "0.9rem", color: "var(--text-primary)", lineHeight: 1.6 }}>
                              <strong style={{fontSize: "0.65rem", color: "var(--text-muted)", display: "block"}}>Script:</strong>
                              {scene.voiceover}
                            </p>
                            <p style={{ fontSize: "0.9rem", color: "var(--text-primary)", lineHeight: 1.6 }}>
                              <strong style={{fontSize: "0.65rem", color: "var(--text-muted)", display: "block"}}>Subtitles:</strong>
                              {scene.caption_text || scene.voiceover}
                            </p>
                            <p style={{ fontSize: "0.78rem", color: "var(--text-secondary)", lineHeight: 1.5, fontStyle: "italic" }}>
                              {scene.visual_description}
                            </p>
                          </>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ) : (
            <div className="card" style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: 160 }}>
              <p style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{t.empty}</p>
            </div>
          )}
        </div>

        {/* ── RIGHT COLUMN ── */}
        <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>

          {/* Video Preview */}
          {step === "complete" && (
            <div className="card" style={{ padding: "0.5rem", background: "black" }}>
              <video 
                src={`${API}/media/final.mp4?t=${Date.now()}`} 
                controls 
                autoPlay 
                playsInline
                loop
                style={{ width: "100%", borderRadius: "0.4rem" }}
              />
            </div>
          )}

          {/* Download button */}
          {step === "complete" && (
            <a
              href={`${API}/pipeline/download`}
              download="coach_miao_video.mp4"
              className="btn-primary"
              style={{ textDecoration: "none", marginBottom: "0.25rem" }}
            >
              {t.download}
            </a>
          )}

          {/* Pipeline card */}
          <div className="card" style={{ padding: 0, overflow: "hidden" }}>
            <div style={{ padding: "0.9rem 1.25rem", borderBottom: "1px solid var(--border)" }}>
              <span className="label">{t.pipeline}</span>
            </div>
            <div style={{ padding: "0 1.25rem" }}>

              {/* Step 1 */}
              <StepRow
                num="01"
                label={t.step1}
                done={!!storyboard}
                loading={step === "boarding"}
              >
                {/* Duration toggle */}
                <div style={{ display: "flex", gap: "0.4rem", marginBottom: "0.5rem" }}>
                  {(["short", "long"] as const).map((m) => (
                    <button
                      key={m}
                      className={`pill${videoMode === m ? " active" : ""}`}
                      style={{ cursor: "pointer", fontSize: "0.65rem", padding: "0.2rem 0.6rem" }}
                      onClick={() => setVideoMode(m)}
                    >
                      {m === "short"
                        ? (lang === "zh" ? "30秒 · 5幕" : "30s · 5 scenes")
                        : (lang === "zh" ? "45秒 · 7幕" : "45s · 7 scenes")}
                    </button>
                  ))}
                </div>
                {step !== "boarding" ? (
                  <button
                    className="btn-ghost"
                    onClick={runStoryboard}
                    disabled={!script.trim()}
                  >
                    {storyboard ? t.regen_board : t.gen_board}
                  </button>
                ) : (
                  <span style={{ fontSize: "0.68rem", color: "var(--text-muted)" }}>{t.working}</span>
                )}
              </StepRow>

              {/* Step 2 */}
              <StepRow
                num="02"
                label={t.step2}
                done={clips.length > 0}
                loading={step === "generating"}
              >
                {canGenerate && (
                  <button className="btn-ghost" onClick={runVideo}>{t.gen_clips}</button>
                )}
                {step === "generating" && (
                  <span style={{ fontSize: "0.68rem", color: "var(--text-muted)" }}>{t.working}</span>
                )}
                {clips.length > 0 && (
                  <span style={{ fontSize: "0.65rem", color: "var(--text-muted)" }}>
                    {cachedCount > 0 && `${cachedCount} ${t.cached}`}
                    {cachedCount > 0 && newCount > 0 && " · "}
                    {newCount > 0 && `${newCount} ${t.generated}`}
                  </span>
                )}
              </StepRow>

              {/* Step 2.5 — Voiceover */}
              <StepRow
                num="02.5"
                label={t.step_voice}
                done={hasVoiceover}
                loading={step === "voicing"}
              >
                {clips.length > 0 && step !== "voicing" && (
                  <button className="btn-ghost" onClick={runVoice}>
                    {hasVoiceover
                      ? (lang === "zh" ? "重新生成配音" : "Regen Voice")
                      : t.gen_voice}
                  </button>
                )}
                {step === "voicing" && (
                  <span style={{ fontSize: "0.68rem", color: "var(--text-muted)" }}>{t.working}</span>
                )}
                {hasVoiceover && (
                  <span style={{ fontSize: "0.65rem", color: "var(--text-muted)" }}>
                    {lang === "zh" ? "配音已就緒 · 合成時自動混音" : "Ready · mixed in on compile"}
                  </span>
                )}
              </StepRow>

              {/* Subtitle config — shown when clips exist */}
              {clips.length > 0 && (
                <div style={{ padding: "0.85rem 0", borderBottom: "1px solid var(--border)" }}>
                  <span style={{ fontSize: "0.68rem", fontWeight: 600, color: "var(--text-secondary)", letterSpacing: "0.06em", display: "block", marginBottom: "0.6rem" }}>
                    {lang === "zh" ? "字幕設定" : "Subtitle Settings"}
                  </span>
                  <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
                    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                      <span style={{ fontSize: "0.65rem", color: "var(--text-muted)" }}>{lang === "zh" ? "位置" : "Position"}</span>
                      <div style={{ display: "flex", gap: "0.3rem" }}>
                        {(["top", "center", "bottom"] as const).map((pos) => (
                          <button
                            key={pos}
                            className={`pill${subPosition === pos ? " active" : ""}`}
                            style={{ cursor: "pointer", fontSize: "0.62rem" }}
                            onClick={() => { setSubPosition(pos); saveSubtitleConfig(pos, subFontSize); }}
                          >
                            {lang === "zh" ? { top: "頂部", center: "置中", bottom: "底部" }[pos] : pos}
                          </button>
                        ))}
                      </div>
                    </div>
                    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: "0.75rem" }}>
                      <span style={{ fontSize: "0.65rem", color: "var(--text-muted)", whiteSpace: "nowrap" }}>
                        {lang === "zh" ? "字體大小" : "Font size"} {subFontSize}px
                      </span>
                      <input
                        type="range"
                        min={18}
                        max={72}
                        value={subFontSize}
                        style={{ flex: 1, accentColor: "var(--accent)" }}
                        onChange={(e) => setSubFontSize(Number(e.target.value))}
                        onMouseUp={() => saveSubtitleConfig(subPosition, subFontSize)}
                        onTouchEnd={() => saveSubtitleConfig(subPosition, subFontSize)}
                      />
                    </div>
                  </div>
                </div>
              )}

              <StepRow
                num="03"
                label={t.step3}
                done={step === "complete"}
                loading={step === "stitching"}
              >
                {clips.length > 0 && step !== "stitching" && step !== "generating" && (
                  <button className="btn-ghost" onClick={runStitch}>{step === "complete" ? (lang === "zh" ? "重新合成" : "Recompile") : t.compile}</button>
                )}
                {step === "stitching" && (
                  <span style={{ fontSize: "0.68rem", color: "var(--text-muted)" }}>{t.working}</span>
                )}
              </StepRow>

            </div>
          </div>

          {/* Character card */}
          {character && (
            <div className="card">
              <span className="label" style={{ display: "block", marginBottom: "0.85rem" }}>{t.character}</span>
              <p style={{ fontSize: "0.92rem", fontWeight: 700, color: "var(--text-primary)", marginBottom: "0.4rem" }}>
                {character.persona_name}
              </p>
              <p style={{ fontSize: "0.82rem", color: "var(--text-secondary)", lineHeight: 1.6, marginBottom: "0.4rem" }}>
                {character.visual_identity}
              </p>
              <div className="divider" style={{ margin: "0.75rem 0" }} />
              <p style={{ fontSize: "0.76rem", color: "var(--text-secondary)", lineHeight: 1.5, fontStyle: "italic" }}>
                {character.brand_tone}
              </p>
            </div>
          )}



          {/* Clips summary */}
          {clips.length > 0 && (
            <div className="card">
              <span className="label" style={{ display: "block", marginBottom: "0.85rem" }}>{t.clips_label}</span>
              <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
                {clips.map((clip) => (
                  <div key={clip.scene_number} style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontSize: "0.7rem", color: "var(--text-secondary)" }}>
                      Scene {clip.scene_number}
                    </span>
                    <span className={`pill ${clip.status === "generated" ? "active" : ""}`}>
                      {clip.status === "cached" ? t.cached : t.generated}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>
      </main>
    </div>
  );
}
