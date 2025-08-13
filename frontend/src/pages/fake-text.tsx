import { useState } from 'react';

const API = process.env.NEXT_PUBLIC_API_URL || '';

type Msg = { sender: string; text: string };

export default function FakeText() {
  const [messages, setMessages] = useState<Msg[]>([
    { sender: 'them', text: 'hey! this is your AI editor.'},
    { sender: 'me', text: 'nice — can you make a fake chat video?'},
    { sender: 'them', text: 'yep! add messages and hit render.'}
  ]);
  const [loading, setLoading] = useState(false);
  const [videoUrl, setVideoUrl] = useState<string>('');

  function update(i:number, key:'sender'|'text', val:string) {
    setMessages(prev => prev.map((m,idx)=> idx===i ? {...m, [key]: val} : m));
  }

  async function render() {
    setLoading(true);
    try {
      const r = await fetch(`${API}/fake-text/render`, {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ messages })
      });
      const json = await r.json();
      if (json.download_url) {
        setVideoUrl(`${API}${json.download_url}`);
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{maxWidth: 840, margin: '0 auto', padding: 16}}>
      <h1 style={{fontSize: 24, fontWeight: 800, marginBottom: 12}}>Fake Text Chat → MP4</h1>
      <p style={{opacity:0.8, marginBottom: 16}}>Use "me" or "them" as the sender to control bubble side.</p>
      <div>
        {messages.map((m, i) => (
          <div key={i} style={{display:'grid', gridTemplateColumns:'100px 1fr', gap: 8, marginBottom: 8}}>
            <select value={m.sender} onChange={e=>update(i,'sender',e.target.value)} style={input}>
              <option value="me">me</option>
              <option value="them">them</option>
            </select>
            <input value={m.text} onChange={e=>update(i,'text',e.target.value)} placeholder="Type message..." style={input}/>
          </div>
        ))}
        <div style={{display:'flex', gap: 8, marginTop: 8}}>
          <button onClick={()=>setMessages([...messages, {sender:'them', text:''}])} style={btn}>+ Add</button>
          <button onClick={()=>setMessages(messages.slice(0,-1))} style={btn}>- Remove</button>
          <button onClick={render} style={primary} disabled={loading}>{loading ? 'Rendering…' : 'Render Video'}</button>
        </div>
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
const btn: React.CSSProperties = { padding: '10px 14px', borderRadius: 10, border: '1px solid #e2e2e2', background: '#fff' };
const primary: React.CSSProperties = { ...btn, background: 'black', color: 'white', borderColor:'black' };
