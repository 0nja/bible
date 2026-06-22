import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faTriangleExclamation, faBookBible } from '@fortawesome/free-solid-svg-icons'
import SermonView from './SermonView.jsx'

export default function Message({ message, voiceSettings, onRegenerate }) {
  if (message.role === 'user') {
    return (
      <div className="flex justify-end">
        <div className="max-w-[80%] rounded-2xl rounded-br-sm bg-petrol-700 px-4 py-2 text-white shadow">
          {message.text}
        </div>
      </div>
    )
  }

  // assistant
  if (message.error) {
    return (
      <div className="flex justify-start">
        <div className="max-w-[92%] rounded-2xl rounded-bl-sm border border-petrol-100 bg-white px-5 py-4 shadow-sm">
          <p className="flex items-center gap-2 text-rose-600">
            <FontAwesomeIcon icon={faTriangleExclamation} />
            {message.error}
          </p>
        </div>
      </div>
    )
  }

  // Conversational (small-talk) reply — a plain text bubble, no sermon.
  if (message.data?.kind === 'chat') {
    return (
      <div className="flex justify-start">
        <div className="flex max-w-[85%] items-start gap-3 rounded-2xl rounded-bl-sm border border-petrol-100 bg-white px-4 py-3 shadow-sm">
          <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-petrol-100 text-petrol-600">
            <FontAwesomeIcon icon={faBookBible} className="text-xs" />
          </span>
          <p className="whitespace-pre-line leading-relaxed text-petrol-800">{message.data.reply}</p>
        </div>
      </div>
    )
  }

  // Full sermon / explanation / comfort.
  return (
    <div className="flex justify-start">
      <div className="max-w-[92%] rounded-2xl rounded-bl-sm border border-petrol-100 bg-white px-5 py-4 shadow-sm">
        <SermonView data={message.data} voiceSettings={voiceSettings} onRegenerate={onRegenerate} />
      </div>
    </div>
  )
}
