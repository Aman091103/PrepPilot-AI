import { useRef, useEffect, useState, useCallback } from 'react';
import Button from '../../ui/Button/Button';
import './VideoPreview.css';

const VideoPreview = ({ isEnabled, onToggle }) => {
  const videoRef = useRef(null);
  const containerRef = useRef(null);
  const [stream, setStream] = useState(null);
  const [error, setError] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [position, setPosition] = useState({ x: null, y: null }); // null = use CSS default
  const [showHandle, setShowHandle] = useState(false);
  
  // Use refs for drag state to avoid stale closure issues
  const dragStateRef = useRef({
    isDragging: false,
    offsetX: 0,
    offsetY: 0
  });

  useEffect(() => {
    if (isEnabled) {
      startVideo();
    } else {
      stopVideo();
    }

    return () => stopVideo();
  }, [isEnabled]);

  const startVideo = async () => {
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: { width: 1280, height: 720 },
        audio: false
      });
      
      setStream(mediaStream);
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
      }
      setError(null);
    } catch (err) {
      console.error('Error accessing camera:', err);
      setError('Unable to access camera');
      onToggle();
    }
  };

  const stopVideo = () => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
    }
  };

  // Mouse move handler - defined outside to use ref
  const handleMouseMove = useCallback((e) => {
    if (!dragStateRef.current.isDragging) return;
    if (!containerRef.current) return;
    
    const newX = e.clientX - dragStateRef.current.offsetX;
    const newY = e.clientY - dragStateRef.current.offsetY;
    
    // Keep within viewport bounds
    const maxX = window.innerWidth - containerRef.current.offsetWidth;
    const maxY = window.innerHeight - containerRef.current.offsetHeight;
    
    setPosition({
      x: Math.max(0, Math.min(newX, maxX)),
      y: Math.max(0, Math.min(newY, maxY))
    });
  }, []);

  // Mouse up handler
  const handleMouseUp = useCallback(() => {
    dragStateRef.current.isDragging = false;
    setIsDragging(false);
    document.removeEventListener('mousemove', handleMouseMove);
    document.removeEventListener('mouseup', handleMouseUp);
  }, [handleMouseMove]);

  // Mouse down handler - starts drag
  const handleMouseDown = useCallback((e) => {
    if (!containerRef.current) return;
    
    e.preventDefault();
    e.stopPropagation();
    
    const rect = containerRef.current.getBoundingClientRect();
    dragStateRef.current = {
      isDragging: true,
      offsetX: e.clientX - rect.left,
      offsetY: e.clientY - rect.top
    };
    
    setIsDragging(true);
    
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  }, [handleMouseMove, handleMouseUp]);

  // Touch handlers for mobile
  const handleTouchMove = useCallback((e) => {
    if (!dragStateRef.current.isDragging) return;
    if (!containerRef.current) return;
    
    const touch = e.touches[0];
    const newX = touch.clientX - dragStateRef.current.offsetX;
    const newY = touch.clientY - dragStateRef.current.offsetY;
    
    const maxX = window.innerWidth - containerRef.current.offsetWidth;
    const maxY = window.innerHeight - containerRef.current.offsetHeight;
    
    setPosition({
      x: Math.max(0, Math.min(newX, maxX)),
      y: Math.max(0, Math.min(newY, maxY))
    });
  }, []);

  const handleTouchStart = useCallback((e) => {
    if (!containerRef.current) return;
    
    const touch = e.touches[0];
    const rect = containerRef.current.getBoundingClientRect();
    
    dragStateRef.current = {
      isDragging: true,
      offsetX: touch.clientX - rect.left,
      offsetY: touch.clientY - rect.top
    };
    
    setIsDragging(true);
  }, []);

  const handleTouchEnd = useCallback(() => {
    dragStateRef.current.isDragging = false;
    setIsDragging(false);
  }, []);

  // Calculate style based on position
  const getPositionStyle = () => {
    if (position.x === null || position.y === null) {
      // Default position: bottom-left
      return {
        bottom: '24px',
        left: '24px',
        right: 'auto',
        top: 'auto'
      };
    }
    return {
      top: `${position.y}px`,
      left: `${position.x}px`,
      bottom: 'auto',
      right: 'auto'
    };
  };

  return (
    <div 
      ref={containerRef}
      className={`video-preview ${isEnabled ? 'video-active' : ''} ${isDragging ? 'dragging' : ''}`}
      style={getPositionStyle()}
      onMouseEnter={() => setShowHandle(true)}
      onMouseLeave={() => !isDragging && setShowHandle(false)}
    >
      {/* Drag Handle */}
      <div 
        className={`drag-handle ${showHandle || isDragging ? 'visible' : ''}`}
        onMouseDown={handleMouseDown}
        onTouchStart={handleTouchStart}
        onTouchMove={handleTouchMove}
        onTouchEnd={handleTouchEnd}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
          <circle cx="5" cy="5" r="2"/>
          <circle cx="12" cy="5" r="2"/>
          <circle cx="19" cy="5" r="2"/>
          <circle cx="5" cy="12" r="2"/>
          <circle cx="12" cy="12" r="2"/>
          <circle cx="19" cy="12" r="2"/>
          <circle cx="5" cy="19" r="2"/>
          <circle cx="12" cy="19" r="2"/>
          <circle cx="19" cy="19" r="2"/>
        </svg>
      </div>

      {isEnabled ? (
        <>
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className="video-element"
          />
          <div className="video-overlay">
            <Button
              variant="danger"
              size="sm"
              onClick={onToggle}
              icon={
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path d="M23 7l-7 5 7 5V7z" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <rect x="1" y="5" width="15" height="14" rx="2" ry="2" strokeWidth="2"/>
                  <line x1="1" y1="1" x2="23" y2="23" strokeWidth="2" strokeLinecap="round"/>
                </svg>
              }
            >
              Stop Camera
            </Button>
          </div>
        </>
      ) : (
        <div className="video-placeholder">
          <Button
            variant="primary"
            onClick={onToggle}
            icon={
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M23 7l-7 5 7 5V7z" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                <rect x="1" y="5" width="15" height="14" rx="2" ry="2" strokeWidth="2"/>
              </svg>
            }
          >
            Enable Camera
          </Button>
          {error && <p className="video-error">{error}</p>}
        </div>
      )}
    </div>
  );
};

export default VideoPreview;