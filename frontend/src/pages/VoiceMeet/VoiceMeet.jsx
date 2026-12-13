
import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { marked } from 'marked';
import { useAuth } from '../../context/AuthContext';
import PageBackground from '../../components/layout/PageBackground/PageBackground';
import Header from '../../components/layout/Header/Header';
import AIAvatar from '../../components/meet/AIAvatar/AIAvatar';
import MeetControls from '../../components/meet/MeetControls/MeetControls';
import Button from '../../components/ui/Button/Button';
import Badge from '../../components/ui/Badge/Badge';
import IconButton from '../../components/ui/IconButton/IconButton';
import CodeEditor from '../../components/ui/CodeEditor/CodeEditor';
import { useVoiceRecognition } from '../../hooks/useVoiceRecognition';
import { useTextToSpeech } from '../../hooks/useTextToSpeech';
import apiService from '../../services/api';
import './VoiceMeet.css';

const AI_CONFIG = {
  avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Sarah',
  name: 'Sarah',
  status: 'online'
};

const VoiceMeet = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [sessionId, setSessionId] = useState(null);
  const [conversationHistory, setConversationHistory] = useState([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [statusMessage, setStatusMessage] = useState('');
  const [code, setCode] = useState('');
  const [codeLanguage, setCodeLanguage] = useState('python');
  const [showCodeEditor, setShowCodeEditor] = useState(false);
  const [contextInfo, setContextInfo] = useState(null);
  const [isCodingQuestion, setIsCodingQuestion] = useState(false);
  const [showConversation, setShowConversation] = useState(false);
  const [evaluationInfo, setEvaluationInfo] = useState(null);
  const [isInterviewComplete, setIsInterviewComplete] = useState(false);
  const [swotAnalysis, setSwotAnalysis] = useState(null);

  const silenceTimerRef = useRef(null);
  const conversationListRef = useRef(null);

  const SILENCE_TIMEOUT = 5000;

  const {
    isSpeaking,
    speak,
    cancel: cancelSpeech
  } = useTextToSpeech();

  const {
    isListening,
    transcript,
    error: speechError,
    startListening,
    stopListening,
    clearTranscript
  } = useVoiceRecognition();

  const clearSilenceTimer = useCallback(() => {
    if (silenceTimerRef.current) {
      clearTimeout(silenceTimerRef.current);
      silenceTimerRef.current = null;
    }
  }, []);

  const processUserResponse = useCallback(async (userText) => {
    const response = await apiService.request('/voice/message', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        transcript: userText,
        is_partial: false
      })
    });

    const aiDisplayText = response.message;
    const aiSpokenText = response.spoken_text || response.message;

    const isCoding = response.written_context ||
      aiDisplayText.toLowerCase().includes('write code') ||
      aiDisplayText.toLowerCase().includes('implement');

    setIsCodingQuestion(isCoding);

    if (isCoding) {
      setShowCodeEditor(true);
    }

    if (response.state === 'complete') {
      setIsInterviewComplete(true);
      setSwotAnalysis(marked.parse(aiDisplayText));
      setContextInfo(null);
      setEvaluationInfo(null);
    } else {
      let writtenHtml = '';

      if (response.written_context) {
        const cleanWritten = response.written_context
          .replace(/\[WRITTEN\]:?/gi, '')
          .trim();

        writtenHtml =
          '<div class="written-context-section">' +
          '<h4 style="color: #00F6FF; margin: 0 0 12px 0; font-size: 13px; text-transform: uppercase;">📝 Written Instructions</h4>' +
          marked.parse(cleanWritten) +
          '</div>';
      }

      const parts = aiDisplayText.split('---');

      if (parts.length > 1) {
        setEvaluationInfo(marked.parse(parts[0].trim()));

        const questionPart = parts.slice(1).join('---').trim();

        setContextInfo(marked.parse(questionPart) + writtenHtml);
      } else {
        setEvaluationInfo(null);
        setContextInfo(marked.parse(aiDisplayText) + writtenHtml);
      }
    }

    setConversationHistory(prev => [
      ...prev,
      {
        id: Date.now(),
        speaker: 'ai',
        text: aiDisplayText,
        timestamp: new Date()
      }
    ]);

    speak(aiSpokenText, {
      onEnd: () => {
        if (response.state === 'complete') {
          setStatusMessage('Interview complete!');
        } else {
          startListening();
          setStatusMessage('Listening...');
        }
      }
    });

    setStatusMessage('AI speaking...');
  }, [sessionId, speak, startListening]);

  const handleSubmitAnswer = useCallback(async () => {
    clearSilenceTimer();

    const answer = transcript.trim();

    if (!answer || isProcessing) return;

    stopListening();

    setConversationHistory(prev => [
      ...prev,
      {
        id: Date.now(),
        speaker: 'user',
        text: answer,
        timestamp: new Date()
      }
    ]);

    clearTranscript();
    setIsProcessing(true);
    setStatusMessage('Processing...');

    try {
      await processUserResponse(answer);
    } catch {
      setStatusMessage('Error');
    } finally {
      setIsProcessing(false);
    }
  }, [
    transcript,
    isProcessing,
    clearSilenceTimer,
    stopListening,
    clearTranscript,
    processUserResponse
  ]);

  const handleSubmitCode = useCallback(async () => {
    const codeText = code.trim();

    if (!codeText || isProcessing) return;

    const voiceAnswer = transcript.trim();

    const finalAnswer = voiceAnswer
      ? voiceAnswer + '\n\n```code\n' + codeText + '\n```'
      : '```code\n' + codeText + '\n```';

    stopListening();
    clearSilenceTimer();

    setConversationHistory(prev => [
      ...prev,
      {
        id: Date.now(),
        speaker: 'user',
        text: finalAnswer,
        timestamp: new Date()
      }
    ]);

    clearTranscript();
    setCode('');
    setIsCodingQuestion(false);
    setIsProcessing(true);
    setStatusMessage('Processing...');

    try {
      await processUserResponse(finalAnswer);
    } catch {
      setStatusMessage('Error');
    } finally {
      setIsProcessing(false);
    }
  }, [
    code,
    transcript,
    isProcessing,
    stopListening,
    clearSilenceTimer,
    clearTranscript,
    processUserResponse
  ]);

  const startSilenceTimer = useCallback(() => {
    clearSilenceTimer();

    if (isCodingQuestion) return;

    console.log('Starting 5s silence timer');

    silenceTimerRef.current = setTimeout(() => {
      console.log('5s silence - auto-submit');
      handleSubmitAnswer();
    }, SILENCE_TIMEOUT);
  }, [
    clearSilenceTimer,
    isCodingQuestion,
    handleSubmitAnswer
  ]);

  const speakWelcome = useCallback((data) => {
    const welcomeText =
      data.welcomeMessage ||
      data.spoken_text ||
      'Hello! Let us begin your interview.';

    setConversationHistory([
      {
        id: Date.now(),
        speaker: 'ai',
        text: welcomeText,
        timestamp: new Date()
      }
    ]);

    speak(welcomeText, {
      onEnd: () => {
        startListening();
        setStatusMessage('Listening...');
      }
    });

    setStatusMessage('AI speaking...');
  }, [speak, startListening]);

  useEffect(() => {
    if (isListening && transcript && transcript.trim()) {
      startSilenceTimer();
    }
  }, [transcript, isListening, startSilenceTimer]);

  useEffect(() => {
    if (location.state?.sessionData && location.state?.sessionId) {
      setSessionId(location.state.sessionId);
      speakWelcome(location.state.sessionData);
    } else {
      navigate('/dashboard');
    }

    return () => {
      cancelSpeech();
      stopListening();
      clearSilenceTimer();
    };
  }, [
    location,
    navigate,
    speakWelcome,
    cancelSpeech,
    stopListening,
    clearSilenceTimer
  ]);

  useEffect(() => {
    if (conversationListRef.current) {
      conversationListRef.current.scrollTop =
        conversationListRef.current.scrollHeight;
    }
  }, [conversationHistory]);

  const handleToggleListening = () => {
    if (isListening) {
      stopListening();
      clearSilenceTimer();
      setStatusMessage('Paused');
    } else {
      if (isSpeaking) {
        cancelSpeech();
      }

      startListening();
      setStatusMessage('Listening...');
    }
  };

  const handleEndSession = () => {
    if (window.confirm('End session?')) {
      cancelSpeech();
      stopListening();
      navigate('/dashboard');
    }
  };

  return (
    <PageBackground variant="meet">
      <div className={`voice-meet-container ${showCodeEditor ? 'with-code-editor' : ''}`}>
        <Header
          variant="meet"
          showBack
          aiInfo={AI_CONFIG}
          actions={
            <>
              <IconButton
                variant={showCodeEditor ? 'primary' : 'default'}
                size="md"
                onClick={() => setShowCodeEditor(!showCodeEditor)}
                title="Code"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <polyline points="16 18 22 12 16 6" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                  <polyline points="8 6 2 12 8 18" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </IconButton>

              <Button variant="danger" size="md" onClick={handleEndSession}>
                End
              </Button>
            </>
          }
        />

        <div className="meet-main">
          <div className="meet-content">
            <div className="meet-ai-section">
              <AIAvatar
                src={AI_CONFIG.avatar}
                name={AI_CONFIG.name}
                isSpeaking={isSpeaking}
                status={AI_CONFIG.status}
              />
            </div>

            <div className="meet-status-section">
              {statusMessage && (
                <Badge
                  variant={isSpeaking ? 'success' : isListening ? 'danger' : 'default'}
                  size="lg"
                  dot
                >
                  {statusMessage}
                </Badge>
              )}

              {speechError && (
                <Badge variant="danger">{speechError}</Badge>
              )}
            </div>

            <div className="transcript-section">
              {transcript ? (
                <div className="live-transcript">
                  <div className="transcript-content">{transcript}</div>
                </div>
              ) : (
                <div className="idle-state">
                  <p>{isListening ? 'Listening... speak now' : 'Click mic to start'}</p>
                </div>
              )}
            </div>

            <div className="meet-controls-section">
              <MeetControls
                isListening={isListening}
                onToggleListening={handleToggleListening}
                onEndSession={handleEndSession}
                disabled={isSpeaking || isProcessing}
              />

              {!isCodingQuestion && transcript && transcript.trim() && (
                <Button
                  variant="success"
                  size="lg"
                  onClick={handleSubmitAnswer}
                  disabled={isProcessing}
                >
                  Submit Answer
                </Button>
              )}

              {isCodingQuestion && code.trim() && (
                <Button
                  variant="success"
                  size="lg"
                  onClick={handleSubmitCode}
                  disabled={isProcessing}
                >
                  Submit Code
                </Button>
              )}
            </div>
          </div>

          {isInterviewComplete && swotAnalysis && (
            <div className="meet-reference-panel swot-panel">
              <div
                className="swot-section"
                style={{
                  background: 'linear-gradient(135deg, rgba(123, 47, 254, 0.15), rgba(0, 246, 255, 0.15))',
                  border: '2px solid rgba(123, 47, 254, 0.5)',
                  borderRadius: '12px',
                  padding: '20px'
                }}
              >
                <h3
                  style={{
                    color: '#7B2FFE',
                    margin: '0 0 16px 0',
                    fontSize: '18px',
                    textTransform: 'uppercase',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px'
                  }}
                >
                  📊 Interview Complete - SWOT Analysis
                </h3>

                <div
                  className="reference-content"
                  dangerouslySetInnerHTML={{ __html: swotAnalysis }}
                />
              </div>
            </div>
          )}

          {!isInterviewComplete && (contextInfo || evaluationInfo) && (
            <div className="meet-reference-panel">
              {evaluationInfo && (
                <div
                  className="evaluation-section"
                  style={{
                    background: 'rgba(0, 200, 100, 0.1)',
                    border: '1px solid rgba(0, 200, 100, 0.3)',
                    borderRadius: '8px',
                    padding: '16px',
                    marginBottom: '16px'
                  }}
                >
                  <h4
                    style={{
                      color: '#00C864',
                      margin: '0 0 12px 0',
                      fontSize: '14px',
                      textTransform: 'uppercase'
                    }}
                  >
                    📊 Evaluation
                  </h4>

                  <div
                    className="reference-content"
                    dangerouslySetInnerHTML={{ __html: evaluationInfo }}
                  />
                </div>
              )}

              {contextInfo && (
                <div
                  className="question-section"
                  style={{
                    background: 'rgba(0, 246, 255, 0.1)',
                    border: '1px solid rgba(0, 246, 255, 0.3)',
                    borderRadius: '8px',
                    padding: '16px'
                  }}
                >
                  <h4
                    style={{
                      color: '#00F6FF',
                      margin: '0 0 12px 0',
                      fontSize: '14px',
                      textTransform: 'uppercase'
                    }}
                  >
                    ❓ Current Question
                  </h4>

                  <div
                    className="reference-content"
                    dangerouslySetInnerHTML={{ __html: contextInfo }}
                  />
                </div>
              )}
            </div>
          )}

          {showCodeEditor && (
            <div className="meet-code-editor-panel">
              <CodeEditor
                value={code}
                onChange={setCode}
                language={codeLanguage}
                onLanguageChange={setCodeLanguage}
                placeholder="Write code here..."
                minHeight={250}
                maxHeight={400}
              />
            </div>
          )}

          <div className={`conversation-sidebar ${showConversation ? 'open' : ''}`}>
            <div className="sidebar-header">
              <h3>Conversation</h3>

              <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                <Badge variant="primary">{conversationHistory.length}</Badge>

                <IconButton
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowConversation(false)}
                  title="Close"
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <line x1="18" y1="6" x2="6" y2="18" strokeWidth="2" strokeLinecap="round" />
                    <line x1="6" y1="6" x2="18" y2="18" strokeWidth="2" strokeLinecap="round" />
                  </svg>
                </IconButton>
              </div>
            </div>

            <div className="conversation-list" ref={conversationListRef}>
              {conversationHistory.map((item) => (
                <div key={item.id} className={`conversation-item item-${item.speaker}`}>
                  <div className="conversation-avatar">
                    {item.speaker === 'user' ? '👤' : '🤖'}
                  </div>

                  <div className="conversation-content">
                    <span className="conversation-name">
                      {item.speaker === 'user'
                        ? (user?.displayName || 'You')
                        : AI_CONFIG.name}
                    </span>

                    <p className="conversation-text">{item.text}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {!showConversation && (
            <button
              className="conversation-toggle-btn"
              onClick={() => setShowConversation(true)}
              title="Show conversation"
              style={{
                position: 'fixed',
                right: '20px',
                bottom: '20px',
                width: '50px',
                height: '50px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, #00F6FF, #7B2FFE)',
                border: 'none',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 4px 20px rgba(0, 246, 255, 0.4)',
                zIndex: 100
              }}
            >
              <span style={{ fontSize: '20px' }}>💬</span>

              {conversationHistory.length > 0 && (
                <span
                  style={{
                    position: 'absolute',
                    top: '-5px',
                    right: '-5px',
                    background: '#FF4444',
                    color: 'white',
                    borderRadius: '50%',
                    width: '22px',
                    height: '22px',
                    fontSize: '12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}
                >
                  {conversationHistory.length}
                </span>
              )}
            </button>
          )}
        </div>
      </div>
    </PageBackground>
  );
};

export default VoiceMeet;