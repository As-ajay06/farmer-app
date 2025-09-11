import React, { useState, useRef, useEffect } from "react";
import { FaMicrophone, FaPaperPlane, FaImage } from "react-icons/fa";

const BACKEND_URL = "http://localhost:5000"; // 🔹 Replace with your backend URL

const ChatbotPage = () => {
  const [messages, setMessages] = useState([]);
  const [textInput, setTextInput] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);

  // ✅ Show fake welcome message on load
  useEffect(() => {
    const timer = setTimeout(() => {
      setMessages([{ type: "bot", content: "👋 Welcome to Agri Help! How can I assist you today?" }]);
    }, 800); // slight delay for animation
    return () => clearTimeout(timer);
  }, []);

  // ✅ Send Text Message
  const handleSend = async () => {
    if (!textInput.trim()) return;

    setMessages((prev) => [...prev, { type: "user", content: textInput }]);

    try {
      const response = await fetch(`${BACKEND_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: textInput }),
      });

      const data = await response.json();
      setMessages((prev) => [...prev, { type: "bot", content: data.reply }]);
    } catch (err) {
      console.error("Error sending text:", err);
      setMessages((prev) => [...prev, { type: "bot", content: "⚠️ Something went wrong, try again." }]);
    }

    setTextInput("");
  };

  // ✅ Upload Image
  const handleImageUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setMessages((prev) => [
      ...prev,
      { type: "user", content: URL.createObjectURL(file), isImage: true },
    ]);

    const formData = new FormData();
    formData.append("image", file);

    try {
      const response = await fetch(`${BACKEND_URL}/upload-image`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      setMessages((prev) => [...prev, { type: "bot", content: data.reply }]);
    } catch (err) {
      console.error("Error uploading image:", err);
      setMessages((prev) => [...prev, { type: "bot", content: "⚠️ Failed to process image." }]);
    }
  };

  // ✅ Record & Upload Voice (toggle start/stop)
  const toggleRecording = async () => {
    if (!isRecording) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const mediaRecorder = new MediaRecorder(stream);
        mediaRecorderRef.current = mediaRecorder;
        chunksRef.current = [];

        mediaRecorder.ondataavailable = (e) => {
          if (e.data.size > 0) chunksRef.current.push(e.data);
        };

        mediaRecorder.start();
        setIsRecording(true);
      } catch (err) {
        console.error("Microphone error:", err);
      }
    } else {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: "audio/wav" });

        setMessages((prev) => [...prev, { type: "user", content: "🎤 Voice message sent" }]);

        const formData = new FormData();
        formData.append("voice", blob, "recording.wav");

        try {
          const response = await fetch(`${BACKEND_URL}/upload-voice`, {
            method: "POST",
            body: formData,
          });

          const data = await response.json();
          setMessages((prev) => [...prev, { type: "bot", content: data.reply }]);
        } catch (err) {
          console.error("Error uploading voice:", err);
          setMessages((prev) => [...prev, { type: "bot", content: "⚠️ Failed to process voice." }]);
        }
      };
      setIsRecording(false);
    }
  };

  return (
    <div className="pt-[300px] md:pt-[250px] px-4 sm:px-6 md:px-10 min-h-screen bg-gray-200">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Left Panel (Desktop Inputs + Heading) */}
        <div className="hidden md:flex flex-col space-y-4 bg-green-800 shadow-lg p-6 shadow-md rounded-lg">
          <h1 className="text-2xl font-bold text-green-300 mb-4">🌾 Kissan Help</h1>

          {/* Text Input */}
          <div className="flex items-center space-x-2">
            <input
              type="text"
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              placeholder="Type your message..."
              className="flex-1 border border-gray-300 rounded-full px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-400"
            />
            <button
              onClick={handleSend}
              className="bg-green-600 text-white px-4 py-2 rounded-full hover:bg-green-700 transition"
            >
              <FaPaperPlane />
            </button>
          </div>

          {/* Image Upload */}
          <label className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg flex items-center justify-center space-x-2 cursor-pointer transition">
            <FaImage />
            <span>Upload Image</span>
            <input type="file" accept="image/*" className="hidden" onChange={handleImageUpload} />
          </label>

          {/* Voice Input */}
          <button
            onClick={toggleRecording}
            className={`px-4 py-2 rounded-lg flex items-center justify-center transition ${
              isRecording
                ? "bg-red-600 hover:bg-red-700 text-white"
                : "bg-blue-600 hover:bg-blue-700 text-white"
            }`}
          >
            <FaMicrophone className="mr-2" />
            {isRecording ? "Recording..." : "Record Voice"}
          </button>
        </div>

        {/* Right Panel (Chat Window) */}
        <div className="md:col-span-2 bg-gray-100 shadow-xl chat-container overflow-y-auto scrollbar-hide rounded-lg p-6 flex flex-col h-[70vh]">
          {/* Heading for Mobile */}
          <h1 className="md:hidden text-xl font-bold text-green-700 mb-4 text-center">
            🌾 Kissan Help
          </h1>

          {/* Chat Messages */}
          <div className="flex-1 overflow-y-auto mb-4 space-y-3">
            {messages.map((msg, index) => (
              <div
                key={index}
                className={`flex ${msg.type === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`px-1 py-1 h-auto rounded-lg max-w-[70%] text-sm sm:text-base animate-fadeIn ${
                    msg.type === "user"
                      ? "bg-green-600 text-white"
                      : "bg-gray-200 text-gray-900"
                  }`}
                >
                  {msg.isImage ? (
                    <img src={msg.content} alt="User upload" className="rounded-lg max-h-40" />
                  ) : (
                    msg.content
                  )}
                </div>
              </div>
            ))}
          </div>

          {/* Mobile Input */}
          <div className="md:hidden flex items-center space-x-2 border-t pt-3">
            {/* Image Button */}
            <label className="bg-green-600 hover:bg-green-700 text-white p-3 rounded-full cursor-pointer transition">
              <FaImage />
              <input type="file" accept="image/*" className="hidden" onChange={handleImageUpload} />
            </label>

            {/* Text Input */}
            <input
              type="text"
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              placeholder="Type..."
              className="flex-1 border border-gray-300 rounded-full px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-400"
            />

            {/* Send Button */}
            <button
              onClick={handleSend}
              className="bg-green-600 text-white px-4 py-2 rounded-full hover:bg-green-700 transition"
            >
              <FaPaperPlane />
            </button>

            {/* Voice Button */}
            <button
              onClick={toggleRecording}
              className={`p-3 rounded-full transition ${
                isRecording
                  ? "bg-red-600 hover:bg-red-700 text-white"
                  : "bg-blue-600 hover:bg-blue-700 text-white"
              }`}
            >
              <FaMicrophone />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatbotPage;
