import './PageBackground.css';

const PageBackground = ({ variant = 'default', children }) => {
  return (
    <div className={`page-background bg-${variant}`}>
      <div className="bg-gradient-overlay" />
      <div className="bg-shapes">
        <div className="bg-shape shape-1" />
        <div className="bg-shape shape-2" />
        <div className="bg-shape shape-3" />
      </div>
      <div className="bg-grid" />
      {children}
    </div>
  );
};

export default PageBackground;