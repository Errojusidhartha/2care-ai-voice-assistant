import { motion, AnimatePresence } from 'framer-motion'
import { AlertCircle } from 'lucide-react'
import { useVoiceAgent } from './hooks/useVoiceAgent'
import { useDarkMode } from './hooks/useDarkMode'
import Header from './components/Header'
import MicButton from './components/MicButton'
import TranscriptPanel from './components/TranscriptPanel'
import ResponsePanel from './components/ResponsePanel'
import AppointmentCard from './components/AppointmentCard'
import { LanguageBadge, LatencyPanel } from './components/LanguageBadge'

export default function App() {
  const { dark, toggle } = useDarkMode()
  const {
    status,
    transcript,
    aiResponse,
    language,
    appointment,
    latency,
    isConnected,
    error,
    startRecording,
    stopRecording,
  } = useVoiceAgent()

  return (
    <div className={`min-h-screen transition-colors duration-500 ${
      dark
        ? 'bg-gradient-to-br from-slate-900 via-blue-950 to-indigo-950'
        : 'bg-gradient-to-br from-blue-600 via-indigo-600 to-purple-700'
    }`}>
      {/* Decorative blobs */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-blue-500/20 rounded-full blur-3xl" />
        <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-indigo-500/20 rounded-full blur-3xl" />
      </div>

      <div className="relative z-10 max-w-lg mx-auto px-4 pb-8">
        <Header
          status={status}
          isConnected={isConnected}
          dark={dark}
          onToggleDark={toggle}
        />

        {/* Error banner */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="mb-4 flex items-center gap-2 bg-red-500/20 border border-red-500/30 rounded-xl px-4 py-3"
            >
              <AlertCircle className="w-4 h-4 text-red-400 shrink-0" />
              <p className="text-sm text-red-300">{error}</p>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Main card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="glass rounded-3xl p-6 space-y-5"
        >
          {/* Language badge */}
          <div className="flex justify-end">
            <LanguageBadge language={language} />
          </div>

          {/* Mic button — centered hero */}
          <div className="flex justify-center py-4">
            <MicButton
              status={status}
              onStart={startRecording}
              onStop={stopRecording}
            />
          </div>

          {/* Transcript */}
          <TranscriptPanel transcript={transcript} />

          {/* AI Response */}
          <ResponsePanel response={aiResponse} isSpeaking={status === 'speaking'} />

          {/* Appointment card */}
          <AppointmentCard appointment={appointment} />

          {/* Latency */}
          <LatencyPanel latency={latency} />
        </motion.div>

        {/* Footer */}
        <p className="text-center text-white/30 text-xs mt-6">
          2Care AI · Multilingual Voice Assistant · v1.0
        </p>
      </div>
    </div>
  )
}
