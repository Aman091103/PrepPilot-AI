import Avatar from '../../ui/Avatar/Avatar';
import './TypingIndicator.css';

const TypingIndicator = ({ aiAvatar, aiName = 'AI Assistant' }) => {
  return (
    <div className="typing-indicator-wrapper">
      <Avatar
        src={aiAvatar}
        alt={aiName}
        size="md"
        status="online"
      />
      <div className="typing-indicator">
        <span></span>
        <span></span>
        <span></span>
      </div>
    </div>
  );
};

export default TypingIndicator;