import { useState, useRef, useEffect } from 'react';
import Button from '../../ui/Button/Button';
import VoiceRecorder from '../VoiceRecorder/VoiceRecorder';
import './ChatInput.css';

const ChatInput = ({ onSend, disabled, placeholder = 'Type your message...', hasCode = false }) => {
  const [message, setMessage] = useState('');
  const textareaRef = useRef(null);

  useEffect(() => {
    adjustTextareaHeight();
  }, [message]);

  const adjustTextareaHeight = () => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      textarea.style.height = Math.min(textarea.scrollHeight, 150) + 'px';
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Allow submit if there's text OR if there's code in the editor
    if ((message.trim() || hasCode) && !disabled) {
      onSend(message.trim());
      setMessage('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleVoiceTranscript = (transcript) => {
    setMessage(prev => prev + ' ' + transcript);
    textareaRef.current?.focus();
  };

  return (
    <form className="chat-input" onSubmit={handleSubmit}>
      <div className="chat-input-wrapper">
        <VoiceRecorder 
          onTranscript={handleVoiceTranscript}
          disabled={disabled}
        />
        
        <textarea
          ref={textareaRef}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          disabled={disabled}
          className="chat-input-field"
          rows="1"
        />

        <Button
          type="submit"
          variant="primary"
          className="chat-input-send"
          disabled={!message.trim() || disabled}
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </Button>
      </div>
      
      <div className="chat-input-hint">
        Press <kbd>Enter</kbd> to send • <kbd>Shift + Enter</kbd> for new line • Click mic for voice
      </div>
    </form>
  );
};

export default ChatInput;