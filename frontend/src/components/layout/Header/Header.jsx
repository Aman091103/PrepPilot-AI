import { useNavigate } from 'react-router-dom';
import Button from '../../ui/Button/Button';
import Avatar from '../../ui/Avatar/Avatar';
import Badge from '../../ui/Badge/Badge';
import './Header.css';

const Header = ({ 
  variant = 'default',
  title,
  showBack = false,
  backTo = '/dashboard',
  aiInfo,
  actions,
  className = ''
}) => {
  const navigate = useNavigate();

  return (
    <header className={`app-header header-${variant} ${className}`}>
      <div className="header-left">
        {showBack && (
          <Button
            variant="ghost"
            size="md"
            onClick={() => navigate(backTo)}
            icon={
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M19 12H5M12 19l-7-7 7-7" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            }
          />
        )}

        {aiInfo ? (
          <div className="header-ai-info">
            <Avatar
              src={aiInfo.avatar}
              alt={aiInfo.name}
              size="md"
              status={aiInfo.status || 'online'}
            />
            <div className="ai-info-text">
              <h2 className="ai-name">{aiInfo.name}</h2>
              <p className="ai-role">{aiInfo.role || 'AI Assistant'}</p>
            </div>
          </div>
        ) : title ? (
          <h1 className="header-title">{title}</h1>
        ) : null}
      </div>

      {actions && (
        <div className="header-actions">
          {actions}
        </div>
      )}
    </header>
  );
};

export default Header;