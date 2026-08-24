import { useEffect, useRef, useState } from 'react'
import './App.css'

const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws/chat'

export default function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [connected, setConnected] = useState(false)
  const [sending, setSending] = useState(false)
  const wsRef = useRef(null)
  const bottomRef = useRef(null)

  useEffect(() => {
    const ws = new WebSocket(WS_URL)
    wsRef.current = ws

    ws.onopen = () => setConnected(true)
    ws.onclose = () => setConnected(false)

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      if (data.type === 'text') {
        setMessages((prev) => appendToLastAssistant(prev, data.text))
      } else if (data.type === 'result') {
        setSending(false)
      }
    }

    return () => ws.close()
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  function appendToLastAssistant(prev, chunk) {
    const last = prev[prev.length - 1]
    if (last && last.role === 'assistant' && last.streaming) {
      const updated = [...prev]
      updated[updated.length - 1] = { ...last, text: last.text + chunk }
      return updated
    }
    return [...prev, { role: 'assistant', text: chunk, streaming: true }]
  }

  function sendPrompt() {
    const prompt = input.trim()
    if (!prompt || !connected || sending) return

    setMessages((prev) => [...prev, { role: 'user', text: prompt }])
    setInput('')
    setSending(true)
    wsRef.current.send(prompt)
  }

  function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      sendPrompt()
    }
  }

  return (
    <div className="chat">
      <header className="chat-header">
        <h1>Claude Agent SDK Chat</h1>
        <span className={`status ${connected ? 'online' : 'offline'}`}>
          {connected ? 'connected' : 'disconnected'}
        </span>
      </header>

      <div className="chat-log">
        {messages.map((message, index) => (
          <div key={index} className={`bubble ${message.role}`}>
            <div className="bubble-role">{message.role}</div>
            <div className="bubble-text">{message.text}</div>
          </div>
        ))}
        {sending && <div className="bubble assistant pending">thinking…</div>}
        <div ref={bottomRef} />
      </div>

      <div className="chat-input">
        <textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask Claude something…"
          rows={2}
        />
        <button onClick={sendPrompt} disabled={!connected || sending || !input.trim()}>
          Send
        </button>
      </div>
    </div>
  )
}
