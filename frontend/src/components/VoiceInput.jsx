/**
 * VoiceInput.jsx — Web Speech API voice-to-text button
 * Appends transcribed text to the parent input via onTranscript callback.
 */

import { useState, useRef, useEffect } from "react";

const SpeechRecognition =
  window.SpeechRecognition || window.webkitSpeechRecognition;

export default function VoiceInput({ onTranscript, disabled = false }) {
  const [listening, setListening] = useState(false);
  const [supported, setSupported] = useState(true);
  const [interim, setInterim] = useState("");
  const recognitionRef = useRef(null);

  useEffect(() => {
    if (!SpeechRecognition) {
      setSupported(false);
      return;
    }
    const recog = new SpeechRecognition();
    recog.continuous = true;
    recog.interimResults = true;
    recog.lang = "en-IN";

    recog.onresult = (event) => {
      let finalText = "";
      let interimText = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const t = event.results[i][0].transcript;
        if (event.results[i].isFinal) finalText += t;
        else interimText += t;
      }
      setInterim(interimText);
      if (finalText) {
        onTranscript(finalText);
        setInterim("");
      }
    };

    recog.onerror = (e) => {
      console.error("Speech recognition error:", e.error);
      setListening(false);
      setInterim("");
    };

    recog.onend = () => {
      setListening(false);
      setInterim("");
    };

    recognitionRef.current = recog;
    return () => recog.abort();
  }, [onTranscript]);

  const toggle = () => {
    if (!recognitionRef.current) return;
    if (listening) {
      recognitionRef.current.stop();
      setListening(false);
    } else {
      recognitionRef.current.start();
      setListening(true);
    }
  };

  if (!supported) {
    return (
      <span className="text-xs text-gray-400 italic">
        Voice input not supported in this browser
      </span>
    );
  }

  return (
    <div className="flex items-center gap-3">
      <button
        type="button"
        onClick={toggle}
        disabled={disabled}
        className={`flex items-center gap-2 px-4 py-2 rounded-xl font-semibold text-sm transition-all shadow
          ${listening
            ? "bg-red-500 hover:bg-red-600 text-white animate-pulse"
            : "bg-emerald-600 hover:bg-emerald-700 text-white"
          } disabled:opacity-40 disabled:cursor-not-allowed`}
      >
        {listening ? (
          <>
            <span className="inline-block w-2 h-2 rounded-full bg-white animate-ping" />
            Stop Recording
          </>
        ) : (
          <>
            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
              <path
                fillRule="evenodd"
                d="M7 4a3 3 0 016 0v6a3 3 0 11-6 0V4zm-1 6a4 4 0 108 0H14a5 5 0 01-10 0H6z"
                clipRule="evenodd"
              />
            </svg>
            Speak
          </>
        )}
      </button>
      {interim && (
        <span className="text-sm text-gray-400 italic truncate max-w-xs">
          "{interim}"
        </span>
      )}
    </div>
  );
}
