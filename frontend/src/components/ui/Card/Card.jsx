import './Card.css';

const Card = ({
  children,
  hover = false,
  glow = false,
  className = '',
  ...props
}) => {
  const classes = [
    'card',
    hover && 'card-hover',
    glow && 'card-glow',
    className
  ].filter(Boolean).join(' ');

  return (
    <div className={classes} {...props}>
      {children}
    </div>
  );
};

export default Card;