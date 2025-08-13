import { useState } from 'react';
const API = process.env.NEXT_PUBLIC_API_URL || '';

export default function Captions() {
  const [video, setVideo] = useState<File|null>(null);
  const [srt, setSrt] = useState<string>('''1
00:00:00,000 --> 00:00:01,800
Hello world

2
00:00:01,800 --> 00:00:03,600
This is a demo caption''');
  const [outUrl, setOutUrl] = useState('');
  const [loading, setLoading] = useState(false);

  async function burn() {
    if (!video) return;
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append('video', video);
      fd.append('srt_text', srt);
      const r = await fetch(`${API}/captions/hardburn`, { method: 'POST', body: fd });
      const json = await r.json();
      if (json.download_url) setOutUrl(`${API}${json.download_url}`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{maxWidth: 840, margin: '0 auto', padding: 16}}>
      <h1 style={{fontSize: 24, fontWeight: 800, marginBottom: 12}}>Hard‑Burn Captions (SRT → Video)</h1>
      <input type="file" accept="video/*" onChange={e=>setVideo(e.target.files?.[0] || null)} style={input} />
      <textarea value={srt} onChange={e=>setSrt(e.target.value)} rows={8} style={{width:'100%', marginTop:8, padding:12, borderRadius:10, border:'1px solid #e2e2e2'}} />
      <button onClick={burn} style={primary} disabled={loading || !video}>{loading ? 'Rendering…' : 'Render'}</button>
      {outUrl && (
        <div style={{marginTop: 16}}>
          <video src={outUrl} controls style={{width:'100%', borderRadius:12}} />
          <a href={outUrl} download style={{display:'inline-block', marginTop: 8}}>Download MP4</a>
        </div>
      )}
    </main>
  )
}

const input: React.CSSProperties = { padding: 12, borderRadius: 10, border: '1px solid #e2e2e2', width: '100%' };
const primary: React.CSSProperties = { ...input, background: 'black', color: 'white', borderColor:'black', textAlign:'center', fontWeight:600, marginTop:8 };
