
import { useState } from 'react';
import Editor from '@monaco-editor/react';
import { marked } from 'marked';
import './CodeEditor.css';

const LANGUAGES = [
  { id: 'python', name: 'Python' },
  { id: 'java', name: 'Java' },
  { id: 'javascript', name: 'JavaScript' },
  { id: 'typescript', name: 'TypeScript' },
  { id: 'sql', name: 'SQL' },
  { id: 'cpp', name: 'C++' },
  { id: 'csharp', name: 'C#' },
  { id: 'go', name: 'Go' },
  { id: 'rust', name: 'Rust' },
  { id: 'c', name: 'C' },
  { id: 'ruby', name: 'Ruby' },
  { id: 'php', name: 'PHP' },
  { id: 'swift', name: 'Swift' },
  { id: 'kotlin', name: 'Kotlin' },
  { id: 'plaintext', name: 'Plain Text' }
];

const CodeEditor = ({
  value = '',
  onChange,
  onLanguageChange,
  language: externalLanguage,
  readOnly = false,
  minHeight = 250,
  maxHeight = 400,
  contextInfo = null,
  onSubmit = null,
  className = ''
}) => {
  const [selectedLanguage, setSelectedLanguage] = useState(null);
  const [showDropdown, setShowDropdown] = useState(false);

  const language = selectedLanguage ?? externalLanguage ?? 'python';

  const handleLanguageSelect = (langId) => {
    setSelectedLanguage(langId);
    setShowDropdown(false);

    if (onLanguageChange) {
      onLanguageChange(langId);
    }
  };

  const handleEditorChange = (newValue) => {
    // Prevent leading newline.
    const cleanedValue = newValue?.replace(/^\n/, '') || '';

    if (onChange) {
      onChange(cleanedValue);
    }
  };

  const handleEditorMount = (editor) => {
    // Remove any leading newline from the model.
    const model = editor.getModel();

    if (model) {
      const content = model.getValue();

      if (content.startsWith('\n')) {
        model.setValue(content.replace(/^\n+/, ''));
      }
    }

    // Ensure editor starts at line 1.
    editor.setScrollTop(0);
    editor.setPosition({ lineNumber: 1, column: 1 });
    editor.focus();
  };

  // Remove leading newlines.
  const cleanValue = value?.replace(/^\n+/, '') || '';

  const currentLang =
    LANGUAGES.find((l) => l.id === language) || LANGUAGES[0];

  return (
    <div className={`code-editor-wrapper ${className}`}>
      {contextInfo && (
        <div className="code-editor-context">
          <div className="context-header">
            <span className="context-icon">📋</span>
            <span className="context-title">Reference Information</span>
          </div>

          <div
            className="context-content markdown-content"
            dangerouslySetInnerHTML={{
              __html:
                typeof contextInfo === 'string' && !contextInfo.startsWith('<')
                  ? marked.parse(contextInfo)
                  : contextInfo
            }}
          />
        </div>
      )}

      <div
        className="code-editor-container"
        style={{ minHeight, maxHeight }}
      >
        <div className="code-editor-header">
          <div className="language-selector">
            <button
              className="language-button"
              onClick={() => setShowDropdown(!showDropdown)}
              type="button"
            >
              <span className="language-name">{currentLang.name}</span>

              <svg
                className={`dropdown-arrow ${showDropdown ? 'open' : ''}`}
                width="12"
                height="12"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
              >
                <polyline
                  points="6 9 12 15 18 9"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </button>

            {showDropdown && (
              <>
                <div
                  className="dropdown-backdrop"
                  onClick={() => setShowDropdown(false)}
                />

                <div className="language-dropdown">
                  {LANGUAGES.map((lang) => (
                    <button
                      key={lang.id}
                      className={`language-option ${lang.id === language ? 'active' : ''}`}
                      onClick={() => handleLanguageSelect(lang.id)}
                      type="button"
                    >
                      {lang.name}
                    </button>
                  ))}
                </div>
              </>
            )}
          </div>

          <span className="editor-hint">Code Editor</span>
        </div>

        <div className="monaco-wrapper" style={{ height: minHeight }}>
          <Editor
            height="100%"
            language={language}
            value={cleanValue}
            onChange={handleEditorChange}
            onMount={handleEditorMount}
            theme="vs-dark"
            options={{
              minimap: { enabled: false },
              fontSize: 14,
              fontFamily: "'Fira Code', 'Consolas', 'Monaco', monospace",
              lineNumbers: 'on',
              roundedSelection: true,
              scrollBeyondLastLine: false,
              automaticLayout: true,
              tabSize: 4,
              insertSpaces: true,
              wordWrap: 'on',
              padding: { top: 0, bottom: 0 },
              readOnly,
              renderLineHighlight: 'line',
              cursorBlinking: 'smooth',
              smoothScrolling: true,
              contextmenu: true,
              folding: false,
              bracketPairColorization: { enabled: true },
              autoClosingBrackets: 'always',
              autoClosingQuotes: 'always',
              lineNumbersMinChars: 2,
              glyphMargin: false,
              lineDecorationsWidth: 0,
              overviewRulerLanes: 0,
              scrollbar: {
                verticalScrollbarSize: 8,
                horizontalScrollbarSize: 8
              }
            }}
            loading={
              <div className="editor-loading">
                <span>Loading...</span>
              </div>
            }
          />
        </div>

        {onSubmit && (
          <div className="code-editor-footer">
            <button
              className="code-submit-btn"
              onClick={() => onSubmit(value)}
              disabled={!value?.trim()}
            >
              <span className="submit-icon"></span>
              Submit Code
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default CodeEditor;