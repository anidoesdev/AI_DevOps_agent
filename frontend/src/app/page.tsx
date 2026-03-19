"use client";
import React,{useState} from "react";
import { Github,Send,Terminal,ExternalLink,Loader2 } from "lucide-react";
// import axios from "axios";
import confetti from 'canvas-confetti';
// import { error } from "console";


export default function Home() {
  const [url,setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [prUrl,setPrUrl] = useState(null);
  const [logs,setLogs] = useState<string[]>([]);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const handleSubmit = async () => {
    setLoading(true);
    setPrUrl(null);
    setLogs([]);
    setErrorMessage(null);
    try{
      const response = await fetch("http://127.0.0.1:8000/fix-repo",{
      method:"POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({repo_url: url})
    });
    const reader = response.body?.getReader()
    const decoder = new TextDecoder();

    while(true){
      const {value, done} = await reader!.read();
      if (done) break;
      const chunk = decoder.decode(value);
      const lines = chunk.split("\n\n");
      lines.forEach(line => {
        if(line.startsWith("data: ")){
          const data = JSON.parse(line.replace("data: ",""));
          if (data.error){
            setErrorMessage(data.error);
            setLogs(prev => [...prev,`Error: ${data.error}`]);
            setLoading(false);
            return;
          }
          if (data.log) setLogs(prev => [...prev, data.log]);
          if (data.pr_url){
            setPrUrl(data.pr_url);
            confetti({
              particleCount:150,
              spread:70,
              origin: { y: 0.6},
              colors: ['#a855f7','#ec4899','#3b82f6']
            });
          }
        }
      })
    }
    
    } catch(err){
      setErrorMessage("Failed to connect to the backend server.")
    }finally{
      setLoading(false);
    }
    
  };

  return(
    <main className="min-h-screen bg-slate-950 text-slate-50 flex flex-col items-center justify-center p-6">
      {/* Glow Effect */}
      <div className="absolute top-0 -z-10 h-full w-full bg-slate-950">
        <div className="absolute bottom-auto left-auto right-0 top-0 h-[500px] w-[500px] -translate-x-[30%] translate-y-[20%] rounded-full bg-[rgba(173,109,244,0.15)] opacity-50 blur-[80px]"></div>
      </div>

      <div className="w-full max-w-2xl space-y-8">
        <div className="text-center space-y-2">
          <h1 className="text-4xl font-bold tracking-tighter sm:text-6xl bg-gradient-to-b from-white to-slate-400 bg-clip-text text-transparent">
            AI DevOps Agent
          </h1>
          <p className="text-slate-400">Automate bug fixes and PRs in seconds.</p>
        </div>
        {errorMessage && (
          <div className="bg-red-500/10 border border-red-500/50 text-red-400 p-4 rounded-xl animate-in shake-in duration-300">
            <div className="flex items-center gap-2">
              <span className="font-bold">⚠️ Error:</span>
              {errorMessage}
            </div>
          </div>
        )}

        <div className="relative group">
          <input 
            type="text"
            placeholder="Paste GitHub Repository URL..."
            className="w-full bg-slate-900/50 border border-slate-800 rounded-xl py-4 px-6 focus:outline-none focus:ring-2 focus:ring-purple-500 transition-all"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
          />
          <button 
            onClick={handleSubmit}
            disabled={loading || !url}
            className="absolute right-2 top-2 bottom-2 bg-purple-600 hover:bg-purple-500 disabled:bg-slate-700 px-4 rounded-lg flex items-center gap-2 transition-all"
          >
            {loading ? <Loader2 className="animate-spin w-4 h-4" /> : <Send className="w-4 h-4" />}
            {loading ? "Fixing..." : "Start Agent"}
          </button>
        </div>

        <div className="bg-black/80 border border-slate-800 rounded-lg p-4 font-mono text-sm h-64 overflow-y-auto shadow-2xl">
        <div className="flex items-center gap-2 mb-2 text-slate-500 border-b border-slate-800 pb-2">
          <Terminal className="w-4 h-4" />
          <span>Agent Logs</span>
        </div>
          {logs.length === 0 && <p className="text-slate-600">Waiting for input...</p>}
          {logs.map((log, i) => (
          <div key={i} className="animate-in fade-in slide-in-from-left-2 duration-300">
            <span className="text-purple-500 mr-2 font-bold">➜</span>
            <span className="text-slate-300">{log}</span>
          </div>
        ))}
          {loading && <div className="animate-pulse inline-block w-2 h-4 bg-purple-500 ml-2" />}
        </div>

        {/* PR Success Message */}
        {prUrl && (
          <div className="bg-emerald-500/10 border border-emerald-500/20 p-6 rounded-xl flex items-center justify-between">
            <div>
              <p className="text-emerald-400 font-medium">Fixes Applied Successfully!</p>
              <p className="text-sm text-slate-400">Your Pull Request is ready for review.</p>
            </div>
            <a 
              href={prUrl} 
              target="_blank" 
              className="flex items-center gap-2 bg-emerald-500 text-white px-4 py-2 rounded-lg hover:bg-emerald-400 transition-all"
            >
              View PR <ExternalLink className="w-4 h-4" />
            </a>
          </div>
        )}
      </div>
    </main>
  )
}
