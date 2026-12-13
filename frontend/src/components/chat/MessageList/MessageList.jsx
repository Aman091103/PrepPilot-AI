import { useEffect, useRef } from 'react';
import MessageBubble from '../MessageBubble/MessageBubble';
import TypingIndicator from '../TypingIndicator/TypingIndicator';
import './MessageList.css';

const MessageList = ({ messages, isTyping, currentUser, aiConfig }) => {
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  return (
    <div className="message-list">
      {messages.map((message) => (
        <MessageBubble
          key={message.id}
          message={message}
          isUser={message.type === 'user'}
          aiAvatar={aiConfig.avatar}
          userName={currentUser?.name}
          aiName={aiConfig.name}
        />
      ))}
      
      {isTyping && (
        <TypingIndicator 
          aiAvatar={aiConfig.avatar}
          aiName={aiConfig.name}
        />
      )}
      
      <div ref={messagesEndRef} />
    </div>
  );
};

export default MessageList;