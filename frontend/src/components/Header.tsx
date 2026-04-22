import { motion } from 'framer-motion'
import { Activity, Sun, Moon, Wifi, WifiOff } from 'lucide-react'
import { AssistantStatus } from '../types'

interface Props {
  status: AssistantStatus
  isConnected: boolean
  dark: boolean
  onToggleDark: () => void
}

const STATUS_CONFIG: Record<AssistantStatus, { label: string; color: string }> = {
  idle: { label: 'Ready', color: 'bg-slate-400' },
  listening: { label: 'Listening...', color: 'bg-green-400' },
  processing: { label: 'Processing...', color: 'bg-yellow-400' },
  speaking: { label: 'Speaking...', color: 'bg-blue-400' },
}

export default function Header({ status, isConnected, dark, onToggleDark }: Props) {
  const { label, color } = STATUS_CONFIG[status]

  return (
    <header className="flex items-center justify-between px-6 py-4">
      {/* Logo */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-lg">
          <Activity className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-lg font-bold text-white leading-none">2Care AI</h1>
          <p className="text-xs text-white/50">Voice Appointment Assistant</p>
        </div>
      </div>

      {/* Right controls */}
      <div className="flex items-center gap-3">
        {/* Connection badge */}
        <div className="flex items-center gap-1.5 glass rounded-full px-3 py-1.5">
          {isConnected
            ? <Wifi className="w-3.5 h-3.5 text-green-400" />
            : <WifiOff className="w-3.5 h-3.5 text-red-400" />}
          <span className="text-xs text-white/70">{isConnected ? 'Connected' : 'Offline'}</span>
        </div>

        {/* Status badge */}
        <motion.div
          className="flex items-center gap-2 glass rounded-full px-3 py-1.5"
          animate={{ opacity: 1 }}
        >
          <motion.span
            className={`w-2 h-2 rounded-full ${color}`}
            animate={status !== 'idle' ? { scale: [1, 1.3, 1] } : {}}
            transition={{ repeat: Infinity, duration: 1 }}
          />
          <span className="text-xs font-medium text-white/80">{label}</span>
        </motion.div>

        {/* Dark mode toggle */}
        <button
          onClick={onToggleDark}
          className="glass rounded-full p-2 text-white/70 hover:text-white transition-colors"
        >
          {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>
      </div>
    </header>
  )
}
