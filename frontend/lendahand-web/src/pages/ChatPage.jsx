import { useState } from "react";
import MessageList from "../components/MessageList";
import SuggestionChips from "../components/SuggestionChips";
import InputBar from "../components/InputBar";
import VoiceIndicator from "../components/VoiceIndicator";

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [isListening, setIsListening] = useState(false);

  const sendMessage = (text) => {
    const userMsg = { sender: "user", text };
    setMessages((prev) => [...prev, userMsg]);

    // Fake AI response for now
    setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        { sender: "ai", text: "Thanks! We're processing your request." }
      ]);
    }, 1000);
  };

  return (
    <div className="h-screen flex flex-col bg-white">
      <div className="flex-1 overflow-y-auto p-6">
        {isListening && (
            <div className="flex justify-center my-6">
                <VoiceIndicator />
             </div>
)}

        <MessageList messages={messages} />

        {messages.length === 0 && (
          <div className="mt-10">
            <p className="text-center text-gray-500 mb-6">
              How can I help you today?
            </p>
            <SuggestionChips onSelect={sendMessage} />
          </div>
        )}
      </div>

      <InputBar
        onSend={sendMessage}
        isListening={isListening}
        setIsListening={setIsListening}
      />
    </div>
  );
}