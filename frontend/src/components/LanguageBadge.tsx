import { motion } from 'framer-motion'
import { Globe, Zap } from 'lucide-react'
import { Language, LatencyMetrics } from '../types'

const LANG_LABELS: Record<Language, string> = {
  EN: '🇬🇧 English',
  HI: '🇮🇳 Hindi',
  TA: '🇮🇳 Tamil',
}

interface LanguageBadgeProps {
  language: Language
}

export function LanguageBadge({ language }: LanguageBadgeProps) {
  return (
    <motion.div
      key={language}
      initial={{ scale: 0.8, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      className="flex items-center gap-2 glass rounded-full px-3 py-1.5"
    >
      <Globe className="w-3.5 h-3.5 text-blue-400" />
      <span className="text-xs font-medium text-white/80">{LANG_LABELS[language]}</span>
    </motion.div>
  )
}

interface LatencyPanelProps {
  latency: LatencyMetrics | null
}

export function LatencyPanel({ latency }: LatencyPanelProps) {
  if (!latency) return null

  const isGood = latency.total_ms < 450

  return (
    <motion.div
      initial={{ opacity: 0, y: 4 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-2xl p-3"
    >
      <div className="flex items-center gap-2 mb-2">
        <Zap className={`w-3.5 h-3.5 ${isGood ? 'text-green-400' : 'text-yellow-400'}`} />
        <span className="text-xs font-semibold text-white/60 uppercase tracking-wider">Latency</span>
        <span className={`ml-auto text-xs font-bold ${isGood ? 'text-green-400' : 'text-yellow-400'}`}>
          {latency.total_ms}ms total
        </span>
      </div>
      <div className="grid grid-cols-3 gap-2">
        {[
          { label: 'STT', value: latency.stt_ms },
          { label: 'Agent', value: latency.agent_ms },
          { label: 'TTS', value: latency.tts_ms },
        ].map(({ label, value }) => (
          <div key={label} className="text-center">
            <p className="text-xs text-white/40">{label}</p>
            <p className="text-xs font-semibold text-white/70">{value}ms</p>
          </div>
        ))}
      </div>
    </motion.div>
  )
}
