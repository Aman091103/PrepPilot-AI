import { marked } from 'marked';
import Avatar from '../../ui/Avatar/Avatar';
import './MessageBubble.css';

// Configure marked for safe inline HTML
marked.setOptions({
  breaks: true,
  gfm: true
});

const MessageBubble = ({ message, isUser, aiAvatar, userName = 'You', aiName = 'AI Assistant' }) => {
  const formatContent = (content) => {
    // Remove [WRITTEN] marker
    content = content.replace(/\[WRITTEN\]:?/gi, '').trim();
    
    // Use marked for full markdown parsing
    return marked.parse(content);
  };

  if (message.type === 'system') {
    return (
      <div className="message-system">
        <div className="message-system-content">
          <span className="message-system-icon">✨</span>
          <span dangerouslySetInnerHTML={{ __html: formatContent(message.content) }} />
        </div>
      </div>
    );
  }

  return (
    <div className={`message-bubble ${isUser ? 'message-user' : 'message-ai'}`}>
      <Avatar
        src={isUser ? null : aiAvatar}
        alt={isUser ? userName : aiName}
        size="md"
        status={isUser ? null : 'online'}
      />
      
      <div className="message-content-wrapper">
        <div className="message-header">
          <span className="message-sender">{isUser ? userName : aiName}</span>
          <span className="message-time">
            {new Date(message.timestamp).toLocaleTimeString([], {
              hour: '2-digit',
              minute: '2-digit'
            })}
          </span>
        </div>
        
        <div className="message-content">
          <div dangerouslySetInnerHTML={{ __html: formatContent(message.content) }} />
        </div>
      </div>
    </div>
  );
};

export default MessageBubble;