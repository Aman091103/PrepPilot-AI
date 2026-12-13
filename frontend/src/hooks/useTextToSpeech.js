
import { useState, useCallback, useEffect, useRef } from 'react';

// Female voice priority list (global constant)
const FEMALE_VOICE_PATTERNS = [
  'Google UK English Female',
  'Google US English Female',
  'Microsoft Zira Desktop',
  'Microsoft Zira',
  'Zira',
  'Microsoft Aria Online',
  'Microsoft Jenny Online',
  'Aria',
  'Jenny',
  'Samantha',
  'Karen',
  'Moira',
  'Tessa',
  'Fiona',
  'Victoria',
  'Female',
  'female'
];

// Helper to find the best female voice from a list
const findFemaleVoice = (voiceList) => {
  if (!voiceList || voiceList.length === 0) return null;

  // Try priority list first
  for (const pattern of FEMALE_VOICE_PATTERNS) {
    const voice = voiceList.find(
      (v) => v.name.includes(pattern) && v.lang.startsWith('en')
    );

    if (voice) return voice;
  }

  // Fallback: any English voice with female keywords
  const femaleVoice = voiceList.find(
    (v) =>
      v.lang.startsWith('en') &&
      (
        v.name.toLowerCase().includes('female') ||
        v.name.toLowerCase().includes('zira') ||
        v.name.toLowerCase().includes('samantha') ||
        v.name.toLowerCase().includes('karen') ||
        v.name.toLowerCase().includes('jenny') ||
        v.name.toLowerCase().includes('aria')
      )
  );

  return femaleVoice || null;
};

export const useTextToSpeech = () => {
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voicesLoaded, setVoicesLoaded] = useState(false);

  const synthRef = useRef(window.speechSynthesis);
  const selectedVoiceRef = useRef(null);

  // Load voices and find female voice
  useEffect(() => {
    // Capture the speech synthesis instance for this effect
    const synth = synthRef.current;

    const loadVoices = () => {
      const availableVoices = synth.getVoices();

      if (availableVoices.length > 0) {
        const femaleVoice = findFemaleVoice(availableVoices);

        if (femaleVoice) {
          selectedVoiceRef.current = femaleVoice;
          console.log('✓ Female voice selected:', femaleVoice.name);
        } else {
          console.log(
            'Available voices:',
            availableVoices.map((v) => `${v.name} (${v.lang})`)
          );
          console.log('No female voice found - will use high pitch');
        }

        setVoicesLoaded(true);
      }
    };

    // Try loading immediately
    loadVoices();

    // Chrome needs onvoiceschanged
    synth.onvoiceschanged = loadVoices;

    // Retry after delays for slow browsers
    const t1 = setTimeout(loadVoices, 100);
    const t2 = setTimeout(loadVoices, 500);
    const t3 = setTimeout(loadVoices, 1000);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);

      synth.onvoiceschanged = null;
      synth.cancel();
    };
  }, []);

  const speak = useCallback((text, options = {}) => {
    synthRef.current.cancel();

    // Get fresh voices if needed
    if (!selectedVoiceRef.current) {
      const freshVoices = synthRef.current.getVoices();
      const femaleVoice = findFemaleVoice(freshVoices);

      if (femaleVoice) {
        selectedVoiceRef.current = femaleVoice;
        console.log('✓ Female voice found on speak:', femaleVoice.name);
      }
    }

    const utterance = new SpeechSynthesisUtterance(text);

    utterance.rate = options.rate || 0.9;
    utterance.volume = options.volume || 1.0;

    // Use female voice or high pitch fallback
    if (selectedVoiceRef.current) {
      utterance.voice = selectedVoiceRef.current;
      utterance.pitch = options.pitch || 1.1;
    } else {
      // No female voice - use higher pitch to sound feminine
      utterance.pitch = 1.4;
      console.log('Using high pitch fallback for feminine voice');
    }

    utterance.onstart = () => {
      setIsSpeaking(true);

      if (options.onStart && typeof options.onStart === 'function') {
        options.onStart();
      }
    };

    utterance.onend = () => {
      setIsSpeaking(false);

      if (options.onEnd && typeof options.onEnd === 'function') {
        options.onEnd();
      }
    };

    utterance.onerror = (event) => {
      console.error('Speech synthesis error:', event);
      setIsSpeaking(false);

      if (options.onError && typeof options.onError === 'function') {
        options.onError(event);
      }
    };

    synthRef.current.speak(utterance);
  }, []);

  const cancel = useCallback(() => {
    synthRef.current.cancel();
    setIsSpeaking(false);
  }, []);

  const pause = useCallback(() => {
    synthRef.current.pause();
  }, []);

  const resume = useCallback(() => {
    synthRef.current.resume();
  }, []);

  return {
    isSpeaking,
    speak,
    cancel,
    pause,
    resume,
    voicesLoaded
  };
};
