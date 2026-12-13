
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
 */
const Timer = ({
  estimatedTime = 180,
  isActive = true,
  onTimeUp,
  onTimeUpdate,
  compact = false,
  resetKey = 0
}) => {
  const [timerState, setTimerState] = useState({
    resetKey,
    elapsedTime: 0
  });

  const hasCalledTimeUp = useRef(false);

  // Derive elapsed time from the current reset key.
  // A changed resetKey automatically starts the timer from zero.
  const elapsedTime =
    timerState.resetKey === resetKey ? timerState.elapsedTime : 0;

  const remainingTime = Math.max(0, estimatedTime - elapsedTime);
  const percentRemaining =
    estimatedTime > 0 ? (remainingTime / estimatedTime) * 100 : 0;

  const getStatus = useCallback(() => {
    if (percentRemaining > 50) return 'normal';
    if (percentRemaining > 20) return 'warning';
    return 'danger';
  }, [percentRemaining]);

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  // Reset the time-up flag when a new question or retry starts.
  useEffect(() => {
    hasCalledTimeUp.current = false;
  }, [resetKey]);

  // Timer effect
  useEffect(() => {
    if (!isActive) return;

    const interval = setInterval(() => {
      setTimerState((prev) => {
        const currentElapsed =
          prev.resetKey === resetKey ? prev.elapsedTime : 0;

        const newTime = currentElapsed + 1;

        if (onTimeUpdate) {
          onTimeUpdate(newTime);
        }

        if (
          newTime >= estimatedTime &&
          onTimeUp &&
          !hasCalledTimeUp.current
        ) {
          hasCalledTimeUp.current = true;
          onTimeUp();
        }

        return {
          resetKey,
          elapsedTime: newTime
        };
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [isActive, estimatedTime, onTimeUp, onTimeUpdate, resetKey]);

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