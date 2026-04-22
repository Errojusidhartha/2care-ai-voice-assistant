import { useRef, useState, useCallback, useEffect } from 'react'
import { WSMessage, AssistantStatus, Language, LatencyMetrics, AppointmentInfo } from '../types'

const WS_URL = 'ws://localhost:8000/ws/audio'

export function useVoiceAgent() {
  const ws = useRef<WebSocket | null>(null)
  const mediaRecorder = useRef<MediaRecorder | null>(null)
  const audioChunks = useRef<Blob[]>([])

  const [status, setStatus] = useState<AssistantStatus>('idle')
  const [transcript, setTranscript] = useState('')
  const [aiResponse, setAiResponse] = useState('')
  const [language, setLanguage] = useState<Language>('EN')
  const [appointment, setAppointment] = useState<AppointmentInfo | null>(null)
  const [latency, setLatency] = useState<LatencyMetrics | null>(null)
  const [sessionId, setSessionId] = useState('')
  const [isConnected, setIsConnected] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // ── Connect WebSocket ────────────────────────────────────────────────────
  const connect = useCallback(() => {
    if (ws.current?.readyState === WebSocket.OPEN) return

    try {
      ws.current = new WebSocket(WS_URL)

      ws.current.onopen = () => {
        setIsConnected(true)
        setError(null)
      }

      ws.current.onclose = () => {
        setIsConnected(false)
        // Auto-retry after 3 seconds
        setTimeout(() => connect(), 3000)
      }

      ws.current.onerror = () => {
        setIsConnected(false)
      }

      ws.current.onmessage = (event) => {
        const msg: WSMessage = JSON.parse(event.data)
        handleMessage(msg)
      }
    } catch (e) {
      setTimeout(() => connect(), 3000)
    }
  }, [])

  const handleMessage = (msg: WSMessage) => {
    switch (msg.type) {
      case 'session':
        setSessionId(msg.session_id || '')
        break
      case 'transcript':
        setTranscript(msg.text || '')
        setStatus('processing')
        break
      case 'language':
        setLanguage((msg.language as Language) || 'EN')
        break
      case 'response':
        setAiResponse(msg.text || '')
        setLatency(msg.latency || null)
        if (msg.appointment) setAppointment(msg.appointment)
        if (msg.audio_base64) playAudio(msg.audio_base64, msg.audio_format || 'mp3')
        setStatus('speaking')
        break
      case 'error':
        setError(msg.message || 'Unknown error')
        setStatus('idle')
        break
    }
  }

  const playAudio = (b64: string, format: string) => {
    const binary = atob(b64)
    const bytes = new Uint8Array(binary.length)
    for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i)
    const blob = new Blob([bytes], { type: `audio/${format}` })
    const url = URL.createObjectURL(blob)
    const audio = new Audio(url)
    audio.onended = () => {
      setStatus('idle')
      URL.revokeObjectURL(url)
    }
    audio.play()
  }

  // ── Start recording ──────────────────────────────────────────────────────
  const startRecording = useCallback(async () => {
    setError(null)
    connect()

    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' })
    audioChunks.current = []

    recorder.ondataavailable = (e) => {
      if (e.data.size > 0) audioChunks.current.push(e.data)
    }

    recorder.onstop = async () => {
      const blob = new Blob(audioChunks.current, { type: 'audio/webm' })
      const arrayBuffer = await blob.arrayBuffer()
      try {
        await waitForConnection()
        if (ws.current?.readyState === WebSocket.OPEN) {
          ws.current.send(arrayBuffer)
          setStatus('processing')
        }
      } catch {
        setError('Connection lost. Please try again.')
        setStatus('idle')
      }
      stream.getTracks().forEach((t) => t.stop())
    }

    recorder.start()
    mediaRecorder.current = recorder
    setStatus('listening')
  }, [connect])

  // ── Stop recording ───────────────────────────────────────────────────────
  const stopRecording = useCallback(() => {
    mediaRecorder.current?.stop()
  }, [])

  // Wait for WS to be open before sending
  const waitForConnection = (): Promise<void> => {
    return new Promise((resolve, reject) => {
      if (ws.current?.readyState === WebSocket.OPEN) return resolve()
      let attempts = 0
      const interval = setInterval(() => {
        attempts++
        if (ws.current?.readyState === WebSocket.OPEN) {
          clearInterval(interval)
          resolve()
        } else if (attempts > 20) {
          clearInterval(interval)
          reject(new Error('WebSocket not ready'))
        }
      }, 100)
    })
  }

  useEffect(() => {
    connect()
    return () => ws.current?.close()
  }, [connect])

  return {
    status,
    transcript,
    aiResponse,
    language,
    appointment,
    latency,
    sessionId,
    isConnected,
    error,
    startRecording,
    stopRecording,
  }
}
