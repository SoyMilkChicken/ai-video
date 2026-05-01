import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Coach Miao | AI Content Studio",
  description: "AI-powered fitness video generation pipeline",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ background: "var(--bg-base)", color: "var(--text-primary)", minHeight: "100vh" }}>{children}</body>
    </html>
  );
}
