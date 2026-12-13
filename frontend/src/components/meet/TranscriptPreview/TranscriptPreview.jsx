
import { useState } from 'react';
import PropTypes from 'prop-types';
import './TranscriptPreview.css';

const TranscriptPreview = ({
  transcript,
  isListening,
  onEdit,
  onSubmit,
  onCancel,
  onContinue,
  isProcessing
}) => {
  const [editState, setEditState] = useState({
    sourceTranscript: transcript,
    text: transcript,
    hasEdits: false
  });

  const editedText =
    editState.sourceTranscript === transcript || editState.hasEdits
      ? editState.text
      : transcript;

  const hasEdits =
    editState.sourceTranscript === transcript && editState.hasEdits;

  const handleTextChange = (e) => {
    const newText = e.target.value;

    setEditState({
      sourceTranscript: transcript,
      text: newText,
      hasEdits: newText !== transcript
    });

    if (onEdit) {
      onEdit(newText);
    }
  };

  const handleSubmit = () => {
    if (onSubmit && editedText.trim()) {
      onSubmit(editedText.trim());

      setEditState({
        sourceTranscript: transcript,
        text: '',
        hasEdits: false
      });
    }
  };

  const handleCancel = () => {
    setEditState({
      sourceTranscript: transcript,
      text: '',
      hasEdits: false
    });

    if (onCancel) {
      onCancel();
    }
  };

  const handleContinue = () => {
    if (onContinue) {
      onContinue();
    }
  };

  const wordCount = editedText.trim().split(/\s+/).filter((w) => w).length;
  const charCount = editedText.length;

  return (
    <div className="transcript-preview">
      <div className="transcript-preview__header">
        <h3 className="transcript-preview__title">
          {isListening && (
            <span className="transcript-preview__live-indicator">● </span>
          )}
          Your Answer
        </h3>

        <div className="transcript-preview__stats">
          <span className="transcript-preview__stat">{wordCount} words</span>
          <span className="transcript-preview__stat">{charCount} characters</span>
        </div>
      </div>

      <div className="transcript-preview__content">
        <textarea
          className="transcript-preview__textarea"
          value={editedText}
          onChange={handleTextChange}
          placeholder={
            isListening
              ? 'Listening...'
              : 'Click the mic to start speaking, or type your answer here...'
          }
          disabled={isProcessing}
          rows={6}
        />

        {hasEdits && (
          <div className="transcript-preview__edit-notice">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
            You've edited the transcript
          </div>
        )}

        {isListening && !editedText && (
          <div className="transcript-preview__listening">
            <div className="transcript-preview__wave">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <p>Listening... Speak now</p>
          </div>
        )}
      </div>

      <div className="transcript-preview__actions">
        <button
          className="transcript-preview__button transcript-preview__button--secondary"
          onClick={handleCancel}
          disabled={isProcessing || !editedText}
          title="Discard answer and start over"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <line x1="18" y1="6" x2="6" y2="18" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            <line x1="6" y1="6" x2="18" y2="18" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          Clear
        </button>

        <button
          className="transcript-preview__button transcript-preview__button--secondary"
          onClick={handleContinue}
          disabled={isProcessing || isListening || !editedText}
          title="Add more to your answer"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M12 5v14M5 12h14" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          Add More
        </button>

        <button
          className="transcript-preview__button transcript-preview__button--primary"
          onClick={handleSubmit}
          disabled={isProcessing || !editedText.trim()}
          title="Submit your answer"
        >
          {isProcessing ? (
            <>
              <div className="transcript-preview__spinner"></div>
              Processing...
            </>
          ) : (
            <>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <line x1="22" y1="2" x2="11" y2="13" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                <polygon points="22 2 15 22 11 13 2 9 22 2" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              Submit Answer
            </>
          )}
        </button>
      </div>

      {isListening && editedText && (
        <div className="transcript-preview__hint">
          💡 Still listening. Click "Submit" when you're done, or keep speaking to add more.
        </div>
      )}
    </div>
  );
};

TranscriptPreview.propTypes = {
  transcript: PropTypes.string.isRequired,
  isListening: PropTypes.bool,
  onEdit: PropTypes.func,
  onSubmit: PropTypes.func.isRequired,
  onCancel: PropTypes.func,
  onContinue: PropTypes.func,
  isProcessing: PropTypes.bool
};

TranscriptPreview.defaultProps = {
  isListening: false,
  isProcessing: false
};

export default TranscriptPreview;