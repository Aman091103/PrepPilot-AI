
import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import PageBackground from '../../components/layout/PageBackground/PageBackground';
import Header from '../../components/layout/Header/Header';
import MessageList from '../../components/chat/MessageList/MessageList';
import ChatInput from '../../components/chat/ChatInput/ChatInput';
import Button from '../../components/ui/Button/Button';
import CodeEditor from '../../components/ui/CodeEditor/CodeEditor';
import Timer from '../../components/ui/Timer/Timer';
import apiService from '../../services/api';
import './ChatInterview.css';

const AI_CONFIG = {
  avatar: 'https://api.dicebear.com/7.x/bottts/svg?seed=Sarah&backgroundColor=00F6FF',
  name: 'Sarah',
  role: 'AI Interview Assistant',
  status: 'online'
};

const CODING_INDICATORS = [
  'write code',
  'implement',
  'code solution',
  'write a function',
  'write a query',
  'write sql',
  'coding challenge',
  'write the code'
];

const ChatInterview = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  // Session & messages
  const [messages, setMessages] = useState([]);
  const [isTyping, setIsTyping] = useState(false);
  const [sessionData, setSessionData] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [error, setError] = useState(null);
  const [isInterviewComplete, setIsInterviewComplete] = useState(false);

  // Code editor
  const [code, setCode] = useState('');
  const [contextInfo, setContextInfo] = useState(null);
  const [showCodeEditor, setShowCodeEditor] = useState(false);
  const [editorWidth, setEditorWidth] = useState(45);
  const [isDragging, setIsDragging] = useState(false);

  // Timer
  const [estimatedTime, setEstimatedTime] = useState(null);
  const [isTimerActive, setIsTimerActive] = useState(false);
  const [timerResetKey, setTimerResetKey] = useState(0);

  const elapsedTimeRef = useRef(0);
  const containerRef = useRef(null);

  // ============= Helper Functions =============

  const addMessage = useCallback((type, content) => {
    setMessages((prev) => [
      ...prev,
      {
        id: Date.now() + Math.random(),
        type,
        content,
        timestamp: new Date()
      }
    ]);
  }, []);

  const resetTimer = useCallback(() => {
    elapsedTimeRef.current = 0;
    setTimerResetKey((prev) => prev + 1);
    setIsTimerActive(true);
  }, []);

  const processAIMessageForContext = useCallback((content, writtenContext = null) => {
    if (writtenContext) {
      setContextInfo(writtenContext.replace(/\[WRITTEN\]:?/gi, '').trim());
      setShowCodeEditor(true);
      return;
    }

    const hasCodeIndicator = CODING_INDICATORS.some((ind) =>
      content.toLowerCase().includes(ind)
    );

    if (hasCodeIndicator) {
      setShowCodeEditor(true);
    }
  }, []);

  const handleResize = useCallback((e) => {
    if (!isDragging || !containerRef.current) return;

    const containerRect = containerRef.current.getBoundingClientRect();
    const mouseX = e.clientX - containerRect.left;

    const newEditorWidth =
      ((containerRect.width - mouseX) / containerRect.width) * 100;

    setEditorWidth(Math.min(60, Math.max(25, newEditorWidth)));
  }, [isDragging]);

  // ============= API Functions =============

  const loadSessionHistory = useCallback(async (currentSessionId, currentSessionData) => {
    try {
      const response = await apiService.getSessionHistory(currentSessionId);

      if (response.messages?.length > 0) {
        const loadedMessages = response.messages.map((msg, index) => ({
          id: msg.id || index,
          type:
            msg.role === 'user'
              ? 'user'
              : msg.role === 'assistant'
                ? 'assistant'
                : 'system',
          content: msg.content,
          timestamp: msg.timestamp ? new Date(msg.timestamp) : new Date()
        }));

        setMessages(loadedMessages);

        const lastAiMsg = response.messages
          .filter((m) => m.role === 'assistant')
          .pop();

        if (lastAiMsg) {
          processAIMessageForContext(lastAiMsg.content);
        }
      } else if (currentSessionData?.welcomeMessage) {
        addMessage('assistant', currentSessionData.welcomeMessage);
      }
    } catch (error) {
      console.error('Error loading session history:', error);

      if (currentSessionData?.welcomeMessage) {
        addMessage('assistant', currentSessionData.welcomeMessage);
      } else {
        setError('Failed to load session history');
      }
    }
  }, [processAIMessageForContext, addMessage]);

  // ============= Effects =============

  // Initialize session
  useEffect(() => {
    const initSession = location.state?.sessionData;
    const initSessionId = location.state?.sessionId;

    if (!initSession || !initSessionId) {
      navigate('/dashboard');
      return;
    }

    setSessionData(initSession);
    setSessionId(initSessionId);

    loadSessionHistory(initSessionId, initSession);
  }, [location, navigate, loadSessionHistory]);

  // Handle resize drag
  useEffect(() => {
    if (!isDragging) return;

    const handleMouseUp = () => setIsDragging(false);

    document.addEventListener('mousemove', handleResize);
    document.addEventListener('mouseup', handleMouseUp);

    document.body.style.cursor = 'col-resize';
    document.body.style.userSelect = 'none';

    return () => {
      document.removeEventListener('mousemove', handleResize);
      document.removeEventListener('mouseup', handleMouseUp);

      document.body.style.cursor = '';
      document.body.style.userSelect = '';
    };
  }, [isDragging, handleResize]);

  // ============= Message Functions =============

  const handleSendMessage = async (content) => {
    if (isInterviewComplete || !sessionId) {
      if (!sessionId) {
        setError('Session not initialized. Please try again.');
      }
      return;
    }

    // Combine message with code if present
    const timeSpent = isTimerActive ? elapsedTimeRef.current : null;
    setIsTimerActive(false);

    let finalMessage = content;

    if (code.trim()) {
      finalMessage = `${content}${content ? '\n\n' : ''}${'```code\n' + code + '\n```'}`;
      setCode('');
    }

    addMessage('user', finalMessage);
    setIsTyping(true);
    setError(null);

    try {
      const response = await apiService.sendMessage(
        sessionId,
        finalMessage,
        timeSpent
      );

      // Handle rejected answers
      if (response.is_rejected) {
        addMessage('system', response.message);
        resetTimer();
        return;
      }

      addMessage('assistant', response.message);

      processAIMessageForContext(
        response.message,
        response.written_context
      );

      // Start timer for questioning or coding states
      if (
        response.estimated_time &&
        (response.state === 'questioning' || response.state === 'awaiting_code')
      ) {
        setEstimatedTime(response.estimated_time);
        resetTimer();
      }

      // Reset context for non-questioning states
      if (!response.written_context && response.state !== 'questioning') {
        setContextInfo(null);
      }

      // Handle interview completion
      if (response.is_complete) {
        setShowCodeEditor(false);
        setContextInfo(null);
        setIsInterviewComplete(true);
        setIsTimerActive(false);
        setEstimatedTime(null);

        addMessage(
          'system',
          '✓ Interview completed! Thank you for your time. Your performance analysis is ready.'
        );
      }
    } catch (error) {
      console.error('Error sending message:', error);

      setError('Failed to send message. Please try again.');

      addMessage(
        'system',
        '⚠️ Error: Could not send your message. Please try again.'
      );

      setIsTimerActive(true);
    } finally {
      setIsTyping(false);
    }
  };

  const handleEndSession = async () => {
    if (!window.confirm('Are you sure you want to end this session?')) return;

    if (sessionId) {
      try {
        await apiService.endSession(sessionId);
      } catch (error) {
        console.error('Error ending session:', error);
      }
    }

    navigate('/dashboard');
  };

  const handleStartNewSession = async () => {
    // Reset all state
    setMessages([]);
    setIsInterviewComplete(false);
    setError(null);
    setCode('');
    setContextInfo(null);
    setShowCodeEditor(false);
    setEstimatedTime(null);
    setIsTimerActive(false);
    setTimerResetKey(0);

    elapsedTimeRef.current = 0;

    if (!sessionData?.employee_id || !sessionData?.project_id) {
      navigate('/dashboard');
      return;
    }

    try {
      const response = await apiService.createSession({
        employee_id: sessionData.employee_id,
        project_id: sessionData.project_id,
        session_type: 'chat',
        client_name: sessionData.client,
        role: sessionData.role,
        skills: sessionData.skills,
        experience_level: sessionData.experienceLevel || 'mid'
      });

      setSessionId(response.session_id || response.id);

      addMessage(
        'assistant',
        response.welcome_message || response.message
      );

      if (response.estimated_time) {
        setEstimatedTime(response.estimated_time);
        resetTimer();
      }
    } catch (err) {
      console.error('Failed to create new session:', err);
      setError('Failed to start new interview. Please try again.');
    }
  };

  // ============= Render =============

  const renderHeaderActions = () => (
    <>
      {estimatedTime && !isInterviewComplete && (
        <Timer
          estimatedTime={estimatedTime}
          isActive={isTimerActive}
          onTimeUpdate={(elapsed) => {
            elapsedTimeRef.current = elapsed;
          }}
          resetKey={timerResetKey}
          compact
        />
      )}

      <Button
        variant={showCodeEditor ? 'primary' : 'ghost'}
        size="md"
        onClick={() => setShowCodeEditor(!showCodeEditor)}
        icon={
          <svg
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
          >
            <polyline
              points="16 18 22 12 16 6"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <polyline
              points="8 6 2 12 8 18"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        }
      >
        {showCodeEditor ? 'Hide Code' : 'Code'}
      </Button>

      <Button
        variant="ghost"
        size="md"
        onClick={() =>
          navigate('/meet', { state: { sessionData, sessionId, messages } })
        }
        icon={
          <svg
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
          >
            <path
              d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"
              strokeWidth="2"
            />
            <path
              d="M19 10v2a7 7 0 0 1-14 0v-2"
              strokeWidth="2"
              strokeLinecap="round"
            />
          </svg>
        }
      >
        Voice Mode
      </Button>

      <Button variant="danger" size="md" onClick={handleEndSession}>
        End
      </Button>
    </>
  );

  return (
    <PageBackground variant="chat">
      <div className="chat-interview-container">
        {error && <div className="error-toast">{error}</div>}

        <Header
          variant="chat"
          showBack
          aiInfo={AI_CONFIG}
          actions={renderHeaderActions()}
        />

        <div
          ref={containerRef}
          className={`chat-main ${showCodeEditor ? 'with-editor' : ''} ${
            isDragging ? 'is-resizing' : ''
          }`}
        >
          <div
            className="chat-messages-area"
            style={
              showCodeEditor
                ? { width: `${100 - editorWidth}%`, flex: 'none' }
                : undefined
            }
          >
            <MessageList
              messages={messages}
              isTyping={isTyping}
              currentUser={user}
              aiConfig={AI_CONFIG}
            />
          </div>

          {showCodeEditor && (
            <>
              <div
                className="resize-handle"
                onMouseDown={(e) => {
                  e.preventDefault();
                  setIsDragging(true);
                }}
                title="Drag to resize panels"
              >
                <div className="resize-handle-bar"></div>
              </div>

              <div
                className="chat-code-editor-panel"
                style={{ width: `${editorWidth}%`, flex: 'none' }}
              >
                <CodeEditor
                  value={code}
                  onChange={setCode}
                  contextInfo={contextInfo}
                  placeholder="Write your code solution here..."
                  minHeight={200}
                  maxHeight={350}
                  showLanguageBadge={false}
                />
              </div>
            </>
          )}
        </div>

        {!isInterviewComplete ? (
          <div className="chat-footer">
            <div className="chat-input-container">
              <ChatInput
                onSend={handleSendMessage}
                disabled={isTyping}
                hasCode={code.trim().length > 0}
                placeholder={
                  code.trim()
                    ? 'Add explanation for your code (optional)...'
                    : 'Type your answer or use voice input...'
                }
              />
            </div>
          </div>
        ) : (
          <div className="chat-footer completion-footer">
            <div className="completion-bar">
              <div className="completion-status">
                <span className="completion-check">✓</span>
                <span className="completion-text">
                  Interview Session Complete
                </span>
              </div>

              <div className="completion-actions-bar">
                <Button
                  variant="primary"
                  size="md"
                  onClick={handleStartNewSession}
                  icon={
                    <svg
                      width="18"
                      height="18"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2"
                    >
                      <path d="M23 4v6h-6M1 20v-6h6" />
                      <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />
                    </svg>
                  }
                >
                  New Session
                </Button>

                <Button
                  variant="ghost"
                  size="md"
                  onClick={() => navigate('/dashboard')}
                  icon={
                    <svg
                      width="18"
                      height="18"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2"
                    >
                      <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
                      <polyline points="9 22 9 12 15 12 15 22" />
                    </svg>
                  }
                >
                  Dashboard
                </Button>
              </div>
            </div>
          </div>
        )}
      </div>
    </PageBackground>
  );
};

export default ChatInterview;