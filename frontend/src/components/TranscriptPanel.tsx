import { motion, AnimatePresence } from 'framer-motion'
import { MessageSquare } from 'lucide-react'

interface Props {
  transcript: string
}

export default function TranscriptPanel({ transcript }: Props) {
  return (
    <div className="glass rounded-2xl p-4 min-h-[80px]">
      <div className="flex items-center gap-2 mb-2">
        <MessageSquare className="w-4 h-4 text-blue-400" />
        <span className="text-xs font-semibold text-white/60 uppercase tracking-wider">You said</span>
      </div>
      <AnimatePresence mode="wait">
        {transcript ? (
          <motion.p
            key={transcript}
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="text-white/90 text-sm leading-relaxed"
          >
            {transcript}
          </motion.p>
        ) : (
          <motion.p
            key="placeholder"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-white/30 text-sm italic"
          >
            Your speech will appear here...
          </motion.p>
        )}
      </AnimatePresence>
    </div>
  )
}
