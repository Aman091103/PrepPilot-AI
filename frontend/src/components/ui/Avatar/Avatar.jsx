import './Avatar.css';

const Avatar = ({
  src,
  alt = 'Avatar',
  size = 'md',
  status,
  border = false,
  className = '',
}) => {
  const classes = [
    'avatar',
    `avatar-${size}`,
    border && 'avatar-border',
    status && 'avatar-status',
    className
  ].filter(Boolean).join(' ');

  return (
    <div className={classes}>
      {src ? (
        <img src={src} alt={alt} className="avatar-img" />
      ) : (
        <div className="avatar-fallback">
          <svg viewBox="0 0 24 24" fill="currentColor">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z"/>
          </svg>
        </div>
      )}
      {status && <span className={`avatar-status-indicator status-${status}`} />}
    </div>
  );
};

export default Avatar;