export default function VoiceIndicator() {
    return (
      <div className="flex items-center gap-2">
        <div className="w-2 h-6 bg-blue-500 animate-bounce"></div>
        <div className="w-2 h-6 bg-blue-500 animate-bounce [animation-delay:-0.15s]"></div>
        <div className="w-2 h-6 bg-blue-500 animate-bounce [animation-delay:-0.3s]"></div>
      </div>
    );
  }