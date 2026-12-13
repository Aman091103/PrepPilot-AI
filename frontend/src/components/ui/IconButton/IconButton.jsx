import './IconButton.css';

const IconButton = ({
  children,
  variant = 'default',
  size = 'md',
  onClick,
  disabled = false,
  className = '',
  title,
  ...props
}) => {
  const classes = [
    'icon-button',
    `icon-button-${variant}`,
    `icon-button-${size}`,
    className
  ].filter(Boolean).join(' ');

  return (
    <button
      className={classes}
      onClick={onClick}
      disabled={disabled}
      title={title}
      {...props}
    >
      {children}
    </button>
  );
};

export default IconButton;