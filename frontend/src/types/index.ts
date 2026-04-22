export type AssistantStatus = 'idle' | 'listening' | 'processing' | 'speaking'
export type Language = 'EN' | 'HI' | 'TA'

export interface LatencyMetrics {
  stt_ms: number
  agent_ms: number
  tts_ms: number
  total_ms: number
}

export interface AppointmentInfo {
  appointment_id?: string
  doctor?: string
  date?: string
  time?: string
  status?: string
}

export interface WSMessage {
  type:
    | 'session'
    | 'transcript'
    | 'language'
    | 'response'
    | 'tool_result'
    | 'error'
    | 'ack'
  session_id?: string
  text?: string
  language?: Language
  audio_base64?: string
  audio_format?: string
  intent?: string
  appointment?: AppointmentInfo
  latency?: LatencyMetrics
  message?: string
  data?: AppointmentInfo
}
