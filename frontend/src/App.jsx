import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import './App.css'

function App() {
  // Chat State
  const [messages, setMessages] = useState([
    { 
      sender: 'ai', 
      content: "Hello! I am your Deep Research Agent. Upload a PDF or ask me to research any topic." 
    }
  ])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  
  // File Upload State
  const [file, setFile] = useState(null)
  const [uploadStatus, setUploadStatus] = useState("")

  // Auto-scroll to bottom
  const chatEndRef = useRef(null)
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  // 1. Handle File Upload
  const handleUpload = async () => {
    if (!file) return alert("Select a file first!")
    const formData = new FormData()
    formData.append("file", file)
    setUploadStatus("⏳ Uploading...")
    
    try {
      await axios.post("http://localhost:8000/ingest", formData, {
        headers: { "Content-Type": "multipart/form-data" }
      })
      setUploadStatus("✅ PDF Ingested!")
      // Add a system message
      setMessages(prev => [...prev, { 
        sender: 'system', 
        content: `📄 File '${file.name}' has been added to the Knowledge Base.` 
      }])
    } catch (error) {
      setUploadStatus("❌ Failed")
    }
  }

  // 2. Handle Sending Message
  const handleSend = async () => {
    if (!input.trim()) return
    
    // Add User Message
    const userMessage = { sender: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput("")
    setLoading(true)

    try {
      // Create Context: We combine the last AI response with the new question
      // This helps the Agent understand "follow-up" questions
      const lastAiMessage = messages.slice().reverse().find(m => m.sender === 'ai');
      const context = lastAiMessage ? `Context from previous turn: ${lastAiMessage.content.substring(0, 500)}... \n\n` : "";
      
      const fullPrompt = `${context} User Query: ${userMessage.content}`;

      const response = await axios.post("http://localhost:8000/research", { 
        topic: fullPrompt 
      })

      // Add AI Response
      setMessages(prev => [...prev, { 
        sender: 'ai', 
        content: response.data.final_report 
      }])
    
    } catch (error) {
      setMessages(prev => [...prev, { 
        sender: 'system', 
        content: "❌ Error: Could not reach the agent." 
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-container">
      {/* --- SIDEBAR (Settings & Upload) --- */}
      <aside className="sidebar">
        <div className="brand">
          <span className="icon">🕵️‍♂️</span> 
          <h2>Deep Research</h2>
        </div>

        <div className="upload-section">
          <h3>📂 Knowledge Base</h3>
          <div className="file-drop-area">
            <input 
              type="file" 
              accept=".pdf"
              onChange={(e) => setFile(e.target.files[0])} 
            />
            <label>{file ? file.name : "Upload PDF Context"}</label>
          </div>
          <button onClick={handleUpload} className="btn-upload">Ingest</button>
          {uploadStatus && <div className="status-badge">{uploadStatus}</div>}
        </div>
      </aside>

      {/* --- CHAT AREA --- */}
      <main className="chat-interface">
        <div className="messages-container">
          {messages.map((msg, index) => (
            <div key={index} className={`message-wrapper ${msg.sender}`}>
              <div className="message-bubble">
                {msg.sender === 'ai' ? (
                  <div className="markdown-body">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                ) : (
                  msg.content
                )}
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="message-wrapper ai">
              <div className="message-bubble loading">
                <div className="dot"></div><div className="dot"></div><div className="dot"></div>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        {/* --- INPUT AREA --- */}
        <div className="input-area">
          <div className="input-box">
            <input 
              type="text" 
              placeholder="Ask anything (e.g., 'Analyze the resume')..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              disabled={loading}
            />
            <button onClick={handleSend} disabled={loading}>
              ⬆
            </button>
          </div>
        </div>
      </main>
    </div>
  )
}

export default App