import './AIAvatar.css';

const AIAvatar = ({ src, name, isSpeaking, status = 'online' }) => {
  return (
    <div className="ai-avatar-container">
      <div className={`ai-avatar-wrapper ${isSpeaking ? 'speaking' : ''}`}>
        <div className="ai-avatar-rings">
          <div className="avatar-ring ring-1"></div>
          <div className="avatar-ring ring-2"></div>
          <div className="avatar-ring ring-3"></div>
        </div>
        
        <div className="ai-avatar-main">
          <img src={src} alt={name} className="ai-avatar-img" />
          <span className={`ai-avatar-status status-${status}`}></span>
        </div>
      </div>
      
      <div className="ai-avatar-info">
        <h3 className="ai-avatar-name">{name}</h3>
        <p className="ai-avatar-title">AI Interview Assistant</p>
      </div>
    </div>
  );
};

export default AIAvatar;