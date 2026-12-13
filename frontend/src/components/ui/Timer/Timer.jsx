import { useState, useEffect, useCallback, useRef } from 'react';
import './Timer.css';

/**
 * Countdown Timer Component
 * 
 * Shows time remaining for answering a question.
 * Changes color based on remaining time:
 * - Green (normal): > 50% time remaining
 * - Yellow (warning): 20-50% time remaining
 * - Red (danger): < 20% time remaining
 * 
 * @param {number} estimatedTime - Total time allowed in seconds
 * @param {boolean} isActive - Whether timer should be counting down
 * @param {function} onTimeUp - Callback when time reaches zero
 * @param {function} onTimeUpdate - Callback with current elapsed time in seconds
 * @param {boolean} compact - Use compact display variant
 * @param {number} resetKey - Change this to force reset the timer
 */
const Timer = ({ 
  estimatedTime = 180, 
  isActive = true, 
  onTimeUp,
  onTimeUpdate,
  compact = false,
  resetKey = 0
}) => {
  const [elapsedTime, setElapsedTime] = useState(0);
  const hasCalledTimeUp = useRef(false);
  
  // Calculate remaining time
  const remainingTime = Math.max(0, estimatedTime - elapsedTime);
  const percentRemaining = (remainingTime / estimatedTime) * 100;
  
  // Determine status based on remaining time percentage
  const getStatus = useCallback(() => {
    if (percentRemaining > 50) return 'normal';
    if (percentRemaining > 20) return 'warning';
    return 'danger';
  }, [percentRemaining]);
  
  // Format time as MM:SS
  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };
  
  // Timer effect
  useEffect(() => {
    if (!isActive) return;
    
    const interval = setInterval(() => {
      setElapsedTime(prev => {
        const newTime = prev + 1;
        
        // Call onTimeUpdate with elapsed time
        if (onTimeUpdate) {
          onTimeUpdate(newTime);
        }
        
        // Check if time is up (only call once)
        if (newTime >= estimatedTime && onTimeUp && !hasCalledTimeUp.current) {
          hasCalledTimeUp.current = true;
          onTimeUp();
        }
        
        return newTime;
      });
    }, 1000);
    
    return () => clearInterval(interval);
  }, [isActive, estimatedTime, onTimeUp, onTimeUpdate]);
  
  // Reset timer when resetKey changes (new question or retry)
  useEffect(() => {
    setElapsedTime(0);
    hasCalledTimeUp.current = false;
  }, [resetKey]);
  
  const status = getStatus();
  
  return (
    <div className={`timer-container status-${status} ${compact ? 'compact' : ''}`}>
      <span className="timer-icon">⏱️</span>
      <div className="timer-display">
        <span className="timer-time">{formatTime(remainingTime)}</span>
        {!compact && (
          <span className="timer-label">
            {remainingTime > 0 ? 'Time Remaining' : 'Time Up!'}
          </span>
        )}
      </div>
    </div>
  );
};

export default Timer;
