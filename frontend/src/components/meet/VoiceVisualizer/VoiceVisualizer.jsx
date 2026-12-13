import './VoiceVisualizer.css';

const VoiceVisualizer = ({ isActive, bars = 40 }) => {
  if (!isActive) return null;

  return (
    <div className="voice-visualizer">
      {[...Array(bars)].map((_, i) => (
        <div
          key={i}
          className="visualizer-bar"
          style={{ animationDelay: `${i * 0.03}s` }}
        />
      ))}
    </div>
  );
};

export default VoiceVisualizer;