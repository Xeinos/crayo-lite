import { useState } from 'react';

const api = process.env.NEXT_PUBLIC_API_URL || '';

export default function Home() {
  return (
    <main style={{maxWidth: 840, margin: '0 auto', padding: 16}}>
      <h1 style={{fontSize: 28, fontWeight: 800}}>crayo‑lite — mobile video tools</h1>
      <p style={{marginTop: 8, opacity: 0.8}}>Create short-form videos in your browser: fake text chat videos, TTS voiceovers, split‑screen, and hard‑burn captions.</p>

      <nav style={{display: 'grid', gap: 12, marginTop: 24}}>
        <a href="/fake-text" style={linkStyle}>Fake Text Chat → MP4</a>
        <a href="/tts" style={linkStyle}>Generate Voiceover (TTS)</a>
        <a href="/split" style={linkStyle}>Split‑Screen Composer</a>
        <a href="/captions" style={linkStyle}>Hard‑Burn Captions (SRT)</a>
      </nav>

      <section style={{marginTop: 32}}>
        <p style={{fontSize: 12, opacity: 0.7}}>API: {api || '(set NEXT_PUBLIC_API_URL)'} </p>
        <p style={{fontSize: 12, opacity: 0.7}}>Tip: Add this to your home screen to install as a PWA.</p>
      </section>
    </main>
  )
}

const linkStyle: React.CSSProperties = {
  padding: 16,
  borderRadius: 12,
  border: '1px solid #e2e2e2',
  textDecoration: 'none',
  color: 'black',
  background: '#fafafa',
  fontWeight: 600
}
