import { useState } from 'react';
const API = process.env.NEXT_PUBLIC_API_URL || '';

export default function Split() {
  const [layout, setLayout] = useState<'vstack'|'hstack'>('vstack');
  const [file1, setFile1] = useState<File|null>(null);
  const [file2, setFile2] = useState<File|null>(null);
  const [videoUrl, setVideoUrl] = useState('');
  const [loading, setLoading] = useState(false);

  async function compose() {
    if (!file1 || !file2) return;
    setLoading(true);
    try {
      const fd = new FormData();
      if (layout==='vstack') {
        fd.append('top', file1);
        fd.append('bottom', file2);
      } else {
        fd.append('left', file1);
        fd.append('right', file2);
      }
      fd.append('layout', layout);
      const r = await fetch(`${API}/video/split-screen`, { method: 'POST', body: fd });
      const json = await r.json();
      if (json.download_url) setVideoUrl(`${API}${json.download_url}`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{maxWidth: 840, margin: '0 auto', padding: 16}}>
      <h1 style={{fontSize: 24, fontWeight: 800, marginBottom: 12}}>Split‑Screen Composer</h1>
      <div style={{display:'grid', gap: 8}}>
        <select value={layout} onChange={e=>setLayout(e.target.value as any)} style={input}>
          <option value="vstack">Vertical Stack (top/bottom)</option>
          <option value="hstack">Horizontal Stack (left/right)</option>
        </select>
        <input type="file" accept="video/*" onChange={e=>setFile1(e.target.files?.[0] || null)} style={input} />
        <input type="file" accept="video/*" onChange={e=>setFile2(e.target.files?.[0] || null)} style={input} />
        <button onClick={compose} style={primary} disabled={loading || !file1 || !file2}>{loading ? 'Composing…' : 'Compose'}</button>
      </div>
      {videoUrl && (
        <div style={{marginTop: 16}}>
          <video src={videoUrl} controls style={{width:'100%', borderRadius:12}} />
          <a href={videoUrl} download style={{display:'inline-block', marginTop: 8}}>Download MP4</a>
        </div>
      )}
    </main>
  )
}

const input: React.CSSProperties = { padding: 12, borderRadius: 10, border: '1px solid #e2e2e2', width: '100%' };
const primary: React.CSSProperties = { ...input, background: 'black', color: 'white', borderColor:'black', textAlign:'center', fontWeight:600 };
