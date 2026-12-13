import { useState } from 'react';
import Button from '../../ui/Button/Button';
import './MeetControls.css';

const MeetControls = ({ 
  isListening, 
  onToggleListening, 
  onEndSession,
  disabled 
}) => {
  return (
    <div className="meet-controls">
      <Button
        variant={isListening ? 'danger' : 'primary'}
        size="lg"
        className="meet-control-main"
        onClick={onToggleListening}
        disabled={disabled}
      >
        {isListening ? (
          <>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <rect x="6" y="4" width="4" height="16" rx="1"/>
              <rect x="14" y="4" width="4" height="16" rx="1"/>
            </svg>
            Pause
          </>
        ) : (
          <>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" strokeWidth="2"/>
              <path d="M19 10v2a7 7 0 0 1-14 0v-2" strokeWidth="2" strokeLinecap="round"/>
            </svg>
            Resume
          </>
        )}
      </Button>

      <Button
        variant="ghost"
        size="md"
        onClick={onEndSession}
      >
        End Session
      </Button>
    </div>
  );
};

export default MeetControls;