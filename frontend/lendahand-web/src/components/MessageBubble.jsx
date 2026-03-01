export default function MessageBubble({ sender, text }) {
    const isUser = sender === "user";
  
    return (
      <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
        <div
          className={`px-4 py-2 rounded-2xl max-w-md ${
            isUser
              ? "bg-black text-white"
              : "bg-gray-100 text-black"
          }`}
        >
          {text}
        </div>
      </div>
    );
  }