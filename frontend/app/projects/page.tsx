"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

interface Project {
  id: string;
  timestamp: string;
  preview_text: string;
  has_video: boolean;
}

export default function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [clearing, setClearing] = useState(false);
  const router = useRouter();

  useEffect(() => {
    fetch(`${API}/projects`)
      .then((r) => r.json())
      .then((data) => {
        setProjects(data.projects || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  async function startNewProject() {
    setClearing(true);
    await fetch(`${API}/pipeline/clear`, { method: "POST" }).catch(() => {});
    router.push("/");
  }

  const formatTime = (ts: string) => {
    try {
      // ts format: YYYYMMDD_HHMMSS
      const y = ts.substring(0, 4);
      const m = ts.substring(4, 6);
      const d = ts.substring(6, 8);
      const h = ts.substring(9, 11);
      const min = ts.substring(11, 13);
      return `${y}-${m}-${d} ${h}:${min}`;
    } catch {
      return ts;
    }
  };

  return (
    <div style={{ minHeight: "100vh", background: "var(--bg-base)" }}>
      {/* ── Header ── */}
      <header style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "1.25rem 2.5rem",
        borderBottom: "1px solid var(--border)",
        background: "var(--bg-base)",
      }}>
        <div style={{ display: "flex", alignItems: "baseline", gap: "0.5rem" }}>
          <span style={{ fontSize: "0.82rem", fontWeight: 700, letterSpacing: "0.08em", color: "var(--text-primary)", textTransform: "uppercase" }}>
            Coach Miao AI
          </span>
          <span style={{ fontSize: "0.65rem", color: "var(--text-muted)", letterSpacing: "0.1em", textTransform: "uppercase" }}>
            Project Management
          </span>
        </div>
        <div style={{ display: "flex", gap: "0.75rem", alignItems: "center" }}>
          <Link href="/" style={{
            fontSize: "0.78rem",
            fontWeight: 600,
            color: "var(--text-secondary)",
            textDecoration: "none",
            padding: "0.35rem 1rem",
            border: "1px solid var(--border)",
            borderRadius: "999px"
          }}>
            Back to Studio
          </Link>
          <button
            onClick={startNewProject}
            disabled={clearing}
            style={{
              fontSize: "0.78rem",
              fontWeight: 600,
              color: "#fff",
              background: "var(--accent)",
              border: "none",
              borderRadius: "999px",
              padding: "0.35rem 1.25rem",
              cursor: clearing ? "not-allowed" : "pointer",
              opacity: clearing ? 0.6 : 1,
            }}
          >
            {clearing ? "Clearing…" : "New Project"}
          </button>
        </div>
      </header>

      {/* ── Content ── */}
      <main style={{ padding: "3rem 2.5rem", maxWidth: 1200, margin: "0 auto" }}>
        <h1 className="display-xl" style={{ color: "var(--text-primary)", marginBottom: "2rem" }}>
          專案管理<br/><span style={{fontSize: "0.4em", color: "var(--text-muted)", display: "block", marginTop: "1rem"}}>Past Works</span>
        </h1>

        {loading ? (
          <p style={{ color: "var(--text-muted)" }}>Loading projects...</p>
        ) : projects.length === 0 ? (
          <div style={{ padding: "4rem 2rem", textAlign: "center", background: "var(--bg-elevated)", borderRadius: "12px", border: "1px dashed var(--border)" }}>
            <p style={{ color: "var(--text-muted)", marginBottom: "1rem" }}>No past works found.</p>
            <Link href="/" style={{ color: "var(--accent)", fontWeight: 600, textDecoration: "none" }}>
              Start a new project
            </Link>
          </div>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))", gap: "1.5rem" }}>
            {projects.map((proj) => (
              <div key={proj.id} style={{
                background: "var(--bg-elevated)",
                border: "1px solid var(--border)",
                borderRadius: "12px",
                overflow: "hidden",
                display: "flex",
                flexDirection: "column"
              }}>
                {/* Video Preview */}
                <div style={{ aspectRatio: "9/16", background: "#000", position: "relative" }}>
                  {proj.has_video ? (
                    <video
                      src={`${API}/archive/${proj.id}/final.mp4`}
                      controls
                      playsInline
                      style={{ width: "100%", height: "100%", objectFit: "contain" }}
                    />
                  ) : (
                    <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", color: "var(--text-muted)", fontSize: "0.8rem" }}>
                      No Final Video
                    </div>
                  )}
                </div>

                {/* Details */}
                <div style={{ padding: "1.25rem", flex: 1, display: "flex", flexDirection: "column" }}>
                  <div style={{ fontSize: "0.7rem", color: "var(--text-muted)", marginBottom: "0.75rem", fontFamily: "monospace" }}>
                    {formatTime(proj.timestamp)}
                  </div>
                  <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)", lineHeight: 1.6, flex: 1 }}>
                    {proj.preview_text}
                  </p>
                  
                  {proj.has_video && (
                    <a
                      href={`${API}/archive/${proj.id}/final.mp4`}
                      download={`coach_miao_${proj.id}.mp4`}
                      style={{
                        display: "inline-block",
                        marginTop: "1rem",
                        padding: "0.5rem",
                        background: "var(--brand-blue)",
                        color: "#fff",
                        textAlign: "center",
                        fontSize: "0.8rem",
                        fontWeight: 600,
                        borderRadius: "6px",
                        textDecoration: "none"
                      }}
                    >
                      Download Video
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
