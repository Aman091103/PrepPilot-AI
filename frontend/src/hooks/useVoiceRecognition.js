import { useState, useRef, useCallback, useEffect } from 'react';

export const useVoiceRecognition = () => {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [error, setError] = useState(null);
  
  const recognitionRef = useRef(null);
  const isListeningRef = useRef(false);
  const transcriptRef = useRef('');

  useEffect(() => {
    transcriptRef.current = transcript;
  }, [transcript]);

  const stopListening = useCallback(() => {
    console.log('Stopping voice recognition');
    isListeningRef.current = false;
    if (recognitionRef.current) {
      try { recognitionRef.current.stop(); } catch (e) {}
    }
    setIsListening(false);
  }, []);

  const startListening = useCallback(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setError('Speech recognition not supported.');
      return;
    }
    console.log('Starting voice recognition');
    setTranscript('');
    setError(null);
    
    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';
    
    recognition.onstart = () => {
      console.log('Recognition started');
      isListeningRef.current = true;
      setIsListening(true);
    };
    
    recognition.onresult = (event) => {
      let finalText = '';
      let interimText = '';
      for (let i = 0; i < event.results.length; i++) {
        const result = event.results[i];
        if (result.isFinal) {
          finalText += result[0].transcript;
        } else {
          interimText += result[0].transcript;
        }
      }
      const displayText = (finalText + ' ' + interimText).trim();
      setTranscript(displayText);
    };
    
    recognition.onerror = (event) => {
      console.error('Recognition error:', event.error);
      if (event.error === 'no-speech' && isListeningRef.current) {
        try { recognition.start(); } catch (e) {}
      } else if (event.error !== 'aborted') {
        setError('Error: ' + event.error);
      }
    };
    
    recognition.onend = () => {
      console.log('Recognition ended');
      if (isListeningRef.current) {
        try { recognition.start(); } catch (e) {
          setIsListening(false);
          isListeningRef.current = false;
        }
      } else {
        setIsListening(false);
      }
    };
    
    recognitionRef.current = recognition;
    isListeningRef.current = true;
    try { recognition.start(); } catch (e) {
      setError('Failed to start.');
    }
  }, []);

  const clearTranscript = useCallback(() => { setTranscript(''); }, []);
  const getTranscript = useCallback(() => transcriptRef.current, []);

  useEffect(() => {
    return () => {
      if (recognitionRef.current) {
        try { recognitionRef.current.stop(); } catch (e) {}
      }
    };
  }, []);

  return { isListening, transcript, error, startListening, stopListening, clearTranscript, getTranscript };
};
