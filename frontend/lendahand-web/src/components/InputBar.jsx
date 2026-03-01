import { useState, useRef } from "react";

export default function InputBar({
  onSend,
  isListening,
  setIsListening
}) {
  const [input, setInput] = useState("");
  const recognitionRef = useRef(null);

  const handleSend = () => {
    if (!input.trim()) return;
    onSend(input);
    setInput("");
  };

  const handleMic = () => {
    if (!("webkitSpeechRecognition" in window || "SpeechRecognition" in window)) {
      alert("Speech recognition not supported in this browser.");
      return;
    }

    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.continuous = false;

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        onSend(transcript);
      
        setTimeout(() => {
          setIsListening(false);
        }, 1000);
      };

    recognition.onerror = () => {
      setIsListening(false);
    };

    recognition.onend = () => {};

    recognitionRef.current = recognition;
    recognition.start();
  };

  return (
    <div className="border-t p-4 flex gap-3 items-center">
      <button
        onClick={handleMic}
        className={`p-3 rounded-full transition ${
          isListening ? "bg-blue-500 text-white" : "bg-gray-200"
        }`}
      >
        🎤
      </button>

      <input
        className="flex-1 border rounded-full px-4 py-2"
        placeholder="Type your message..."
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && handleSend()}
      />

      <button
        onClick={handleSend}
        className="px-4 py-2 bg-black text-white rounded-full"
      >
        Send
      </button>
    </div>
  );
}