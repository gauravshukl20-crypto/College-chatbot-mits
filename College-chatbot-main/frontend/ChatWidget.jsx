import React, { useState } from 'react'

export default function ChatWidget(){
  const [message, setMessage] = useState('')
  const [reply, setReply] = useState(null)
  const [sources, setSources] = useState([])
  const [actions, setActions] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function send(){
    if(!message) return
    setLoading(true)
    setError(null)
    setReply(null)
    setSources([])
    setActions([])
    try{
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({message, history: []})
      })
      if(!res.ok){
        const txt = await res.text()
        throw new Error(`Server error: ${res.status} ${txt}`)
      }
      const data = await res.json()
      setReply(data.reply || null)
      setSources(data.sources || [])
      setActions(data.actions || [])
    }catch(err){
      setError(err.message)
    }finally{ setLoading(false) }
  }

  function handleAction(a){
    if(a.type === 'navigate' && a.url){
      window.open(a.url, '_blank')
    }
  }

  return (
    <div style={{border:'1px solid #ddd', padding:12, width:360, fontFamily:'Arial, sans-serif'}}>
      <div style={{marginBottom:8, fontWeight:700}}>College Chatbot</div>
      <textarea value={message} onChange={(e)=>setMessage(e.target.value)} rows={4} style={{width:'100%', boxSizing:'border-box'}} placeholder='Ask about admissions, courses, contacts...' />
      <div style={{marginTop:8, display:'flex', gap:8}}>
        <button onClick={send} disabled={loading || !message} style={{padding:'6px 12px'}}>Send</button>
        <button onClick={()=>{setMessage(''); setReply(null); setSources([]); setActions([]); setError(null)}} style={{padding:'6px 12px'}}>Clear</button>
      </div>

      {loading && (<div style={{marginTop:10}}>Loading…</div>)}
      {error && (<div style={{marginTop:10, color:'crimson'}}>Error: {error}</div>)}

      {reply && (
        <div style={{marginTop:12}}>
          <div style={{fontWeight:700}}>Reply</div>
          <div style={{whiteSpace:'pre-wrap', marginTop:6}}>{reply}</div>
        </div>
      )}

      {actions && actions.length > 0 && (
        <div style={{marginTop:12}}>
          <div style={{fontWeight:700}}>Actions</div>
          <div style={{display:'flex', gap:8, marginTop:6, flexWrap:'wrap'}}>
            {actions.map((a, i) => (
              <button key={i} onClick={()=>handleAction(a)} style={{padding:'6px 10px'}}>{a.type === 'navigate' ? 'Open link' : a.type}</button>
            ))}
          </div>
        </div>
      )}

      {sources && sources.length > 0 && (
        <div style={{marginTop:12}}>
          <div style={{fontWeight:700}}>Sources</div>
          <ul style={{paddingLeft:18, marginTop:6}}>
            {sources.map((s, i) => (
              <li key={s.id || i} style={{marginBottom:8}}>
                <div><a href={s.url} target="_blank" rel="noopener noreferrer">{s.title || s.url}</a></div>
                {s.snippet && <div style={{fontSize:12, color:'#444', marginTop:4, whiteSpace:'pre-wrap'}}>{s.snippet.length>500? s.snippet.slice(0,500)+'…': s.snippet}</div>}
                {s.score !== undefined && <div style={{fontSize:11, color:'#666', marginTop:4}}>score: {s.score.toFixed(3)}</div>}
              </li>
            ))}
          </ul>
        </div>
      )}
      <div style={{marginTop:10, fontSize:12, color:'#666'}}>Try: "Where's the exam timetable?"</div>
    </div>
  )
}
