import { useState, useRef, useCallback } from 'react';
import './VoiceRecorder.css';

const VoiceRecorder = ({ onTranscript, disabled }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [transcript, setTranscript] = useState('');
  const recognitionRef = useRef(null);
  const isPausedRef = useRef(false); // Use ref to avoid stale closure
  const isRecordingRef = useRef(false);
  const shouldRestartRef = useRef(false);

  const startRecording = useCallback(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = true;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.lang = 'en-US';

      let finalTranscript = '';

      recognitionRef.current.onresult = (event) => {
        let interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const result = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            finalTranscript += result + ' ';
          } else {
            interimTranscript += result;
          }
        }

        setTranscript(finalTranscript + interimTranscript);
      };

      recognitionRef.current.onend = () => {
        // Only restart if we're recording and should restart (not paused, not stopping)
        if (isRecordingRef.current && shouldRestartRef.current) {
          try {
            recognitionRef.current.start();
          } catch (e) {
            // Ignore - already started
          }
        }
      };

      recognitionRef.current.onerror = (event) => {
        if (event.error !== 'aborted') {
          console.error('Speech recognition error:', event.error);
        }
      };

      recognitionRef.current.start();
      setIsRecording(true);
      isRecordingRef.current = true;
      shouldRestartRef.current = true;
    } else {
      alert('Speech recognition not supported in this browser');
    }
  }, []);

  const stopAndSend = useCallback(() => {
    shouldRestartRef.current = false;
    isRecordingRef.current = false;
    
    if (recognitionRef.current) {
      recognitionRef.current.stop();
    }
    
    setIsRecording(false);
    setIsPaused(false);
    isPausedRef.current = false;
    
    // Send transcript
    if (transcript.trim() && onTranscript) {
      onTranscript(transcript.trim());
    }
    setTranscript('');
  }, [transcript, onTranscript]);

  const togglePause = useCallback(() => {
    if (!recognitionRef.current) return;

    if (isPausedRef.current) {
      // Resume - restart recognition
      shouldRestartRef.current = true;
      try {
        recognitionRef.current.start();
      } catch (e) {
        // Already running
      }
      setIsPaused(false);
      isPausedRef.current = false;
    } else {
      // Pause - stop recognition but don't send
      shouldRestartRef.current = false;
      recognitionRef.current.stop();
      setIsPaused(true);
      isPausedRef.current = true;
    }
  }, []);

  const cancelRecording = useCallback(() => {
    shouldRestartRef.current = false;
    isRecordingRef.current = false;
    
    if (recognitionRef.current) {
      recognitionRef.current.stop();
    }
    
    setIsRecording(false);
    setIsPaused(false);
    isPausedRef.current = false;
    setTranscript('');
  }, []);

  return (
    <div className="voice-recorder">
      {!isRecording ? (
        <button
          className="voice-btn voice-btn-start"
          onClick={startRecording}
          disabled={disabled}
          title="Start voice input"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" strokeWidth="2"/>
            <path d="M19 10v2a7 7 0 0 1-14 0v-2" strokeWidth="2" strokeLinecap="round"/>
          </svg>
        </button>
      ) : (
        <div className="voice-controls">
          {/* Cancel button */}
          <button
            className="voice-btn voice-btn-cancel"
            onClick={cancelRecording}
            title="Cancel recording"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
          
          {/* Pause/Resume button */}
          <button
            className={`voice-btn voice-btn-pause ${isPaused ? 'paused' : ''}`}
            onClick={togglePause}
            title={isPaused ? 'Resume recording' : 'Pause recording'}
          >
            {isPaused ? (
              <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                <polygon points="5 3 19 12 5 21 5 3"/>
              </svg>
            ) : (
              <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                <rect x="6" y="4" width="4" height="16"/>
                <rect x="14" y="4" width="4" height="16"/>
              </svg>
            )}
          </button>
          
          {/* Send button */}
          <button
            className="voice-btn voice-btn-send"
            onClick={stopAndSend}
            title="Send message"
            disabled={!transcript.trim()}
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
            </svg>
          </button>
          
          {isRecording && !isPaused && (
            <div className="recording-indicator">
              <span className="recording-pulse" />
              <span className="recording-text">Recording...</span>
            </div>
          )}
          {isPaused && (
            <div className="recording-indicator paused">
              <span className="recording-text">Paused</span>
            </div>
          )}
        </div>
      )}
      {transcript && (
        <div className="transcript-preview">
          {transcript}
        </div>
      )}
    </div>
  );
};

export default VoiceRecorder;