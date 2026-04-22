import { motion, AnimatePresence } from 'framer-motion'
import { Calendar, Clock, User, CheckCircle, XCircle, RefreshCw } from 'lucide-react'
import { AppointmentInfo } from '../types'

interface Props {
  appointment: AppointmentInfo | null
}

const STATUS_ICON: Record<string, JSX.Element> = {
  scheduled: <CheckCircle className="w-4 h-4 text-green-400" />,
  cancelled: <XCircle className="w-4 h-4 text-red-400" />,
  rescheduled: <RefreshCw className="w-4 h-4 text-yellow-400" />,
}

export default function AppointmentCard({ appointment }: Props) {
  return (
    <AnimatePresence>
      {appointment && (
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 10 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95 }}
          transition={{ type: 'spring', stiffness: 300, damping: 25 }}
          className="glass rounded-2xl p-4 border border-blue-500/20"
        >
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-semibold text-blue-400 uppercase tracking-wider">Appointment</span>
            {appointment.status && (STATUS_ICON[appointment.status] || null)}
          </div>

          <div className="space-y-2">
            {appointment.doctor && (
              <div className="flex items-center gap-2 text-sm text-white/80">
                <User className="w-4 h-4 text-white/40" />
                <span>Dr. {appointment.doctor}</span>
              </div>
            )}
            {appointment.date && (
              <div className="flex items-center gap-2 text-sm text-white/80">
                <Calendar className="w-4 h-4 text-white/40" />
                <span>{appointment.date}</span>
              </div>
            )}
            {appointment.time && (
              <div className="flex items-center gap-2 text-sm text-white/80">
                <Clock className="w-4 h-4 text-white/40" />
                <span>{appointment.time}</span>
              </div>
            )}
          </div>

          {appointment.status && (
            <div className="mt-3 pt-3 border-t border-white/10">
              <span className={`text-xs font-medium capitalize px-2 py-1 rounded-full ${
                appointment.status === 'scheduled' ? 'bg-green-500/20 text-green-400' :
                appointment.status === 'cancelled' ? 'bg-red-500/20 text-red-400' :
                'bg-yellow-500/20 text-yellow-400'
              }`}>
                {appointment.status}
              </span>
            </div>
          )}
        </motion.div>
      )}
    </AnimatePresence>
  )
}
