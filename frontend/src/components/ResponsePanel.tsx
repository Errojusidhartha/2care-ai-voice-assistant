import { motion, AnimatePresence } from 'framer-motion'
import { Bot, Volume2 } from 'lucide-react'

interface Props {
  response: string
  isSpeaking: boolean
}

export default function ResponsePanel({ response, isSpeaking }: Props) {
  return (
    <div className="glass rounded-2xl p-4 min-h-[100px]">
      <div className="flex items-center gap-2 mb-2">
        <Bot className="w-4 h-4 text-indigo-400" />
        <span className="text-xs font-semibold text-white/60 uppercase tracking-wider">2Care AI</span>
        {isSpeaking && (
          <motion.div
            className="ml-auto flex items-center gap-1 text-blue-400"
            animate={{ opacity: [1, 0.4, 1] }}
            transition={{ repeat: Infinity, duration: 1 }}
          >
            <Volume2 className="w-3.5 h-3.5" />
            <span className="text-xs">Speaking</span>
          </motion.div>
        )}
      </div>

      <AnimatePresence mode="wait">
        {response ? (
          <motion.p
            key={response}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
            className="text-white/90 text-sm leading-relaxed"
          >
            {response}
          </motion.p>
        ) : (
          <motion.p
            key="placeholder"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-white/30 text-sm italic"
          >
            AI response will appear here...
          </motion.p>
        )}
      </AnimatePresence>
    </div>
  )
}
