import { motion, AnimatePresence } from 'framer-motion'
import { Mic, MicOff, Loader2 } from 'lucide-react'
import { AssistantStatus } from '../types'

interface Props {
  status: AssistantStatus
  onStart: () => void
  onStop: () => void
}

export default function MicButton({ status, onStart, onStop }: Props) {
  const isListening = status === 'listening'
  const isProcessing = status === 'processing'
  const isSpeaking = status === 'speaking'
  const isActive = isListening || isProcessing || isSpeaking

  const handleClick = () => {
    if (isListening) onStop()
    else if (status === 'idle') onStart()
  }

  return (
    <div className="flex flex-col items-center gap-4">
      <div className="relative flex items-center justify-center">
        {/* Pulse rings when listening */}
        <AnimatePresence>
          {isListening && (
            <>
              {[1, 2, 3].map((i) => (
                <motion.span
                  key={i}
                  className="absolute rounded-full border-2 border-green-400/40"
                  initial={{ width: 80, height: 80, opacity: 0.6 }}
                  animate={{ width: 80 + i * 40, height: 80 + i * 40, opacity: 0 }}
                  transition={{ duration: 1.6, delay: i * 0.3, repeat: Infinity }}
                />
              ))}
            </>
          )}
        </AnimatePresence>

        {/* Main button */}
        <motion.button
          onClick={handleClick}
          disabled={isProcessing || isSpeaking}
          whileTap={{ scale: 0.92 }}
          whileHover={{ scale: 1.05 }}
          className={`
            relative z-10 w-20 h-20 rounded-full flex items-center justify-center
            shadow-2xl transition-all duration-300 disabled:cursor-not-allowed
            ${isListening
              ? 'bg-gradient-to-br from-green-400 to-emerald-600 shadow-green-500/40'
              : isProcessing
              ? 'bg-gradient-to-br from-yellow-400 to-orange-500 shadow-yellow-500/40'
              : isSpeaking
              ? 'bg-gradient-to-br from-blue-400 to-indigo-600 shadow-blue-500/40'
              : 'bg-gradient-to-br from-blue-500 to-indigo-700 shadow-blue-500/30 hover:shadow-blue-500/50'
            }
          `}
        >
          {isProcessing ? (
            <Loader2 className="w-8 h-8 text-white animate-spin" />
          ) : isListening ? (
            <MicOff className="w-8 h-8 text-white" />
          ) : (
            <Mic className="w-8 h-8 text-white" />
          )}
        </motion.button>
      </div>

      <p className="text-sm text-white/50">
        {isListening
          ? 'Tap to stop recording'
          : isProcessing
          ? 'Analyzing your request...'
          : isSpeaking
          ? 'Playing response...'
          : 'Tap to speak'}
      </p>
    </div>
  )
}
