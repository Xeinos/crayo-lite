import { useState } from 'react';

const API = process.env.NEXT_PUBLIC_API_URL || '';

export default function TTS() {
  const [text, setText] = useState('This is a free offline TTS generated with espeak.');
  const [audioUrl, setAudioUrl] = useState('');
  const [loading, setLoading] = useState(false);

  async function generate() {
    setLoading(true);
    try {
      const r = await fetch(`${API}/tts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });
      const json = await r.json();
      if (json.download_url) {
        setAudioUrl(`${API}${json.download_url}`);
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{maxWidth: 840, margin: '0 auto', padding: 16}}>
      <h1 style={{fontSize: 24, fontWeight: 800, marginBottom: 12}}>Text → Speech (Offline)</h1>
      <textarea value={text} onChange={e=>setText(e.target.value)} rows={5} style={{width:'100%', padding:12, borderRadius:10, border:'1px solid #e2e2e2'}} />
      <div style={{display:'flex', gap: 8, marginTop: 8}}>
        <button onClick={generate} style={primary} disabled={loading}>{loading ? 'Generating…' : 'Generate'}</button>
      </div>
      {audioUrl && (
        <div style={{marginTop: 16}}>
          <audio src={audioUrl} controls />
          <a href={audioUrl} download style={{display:'inline-block', marginLeft: 12}}>Download WAV</a>
        </div>
      )}
    </main>
  )
}

const primary: React.CSSProperties = { padding: '10px 14px', borderRadius: 10, border: '1px solid black', background: 'black', color: 'white' };
