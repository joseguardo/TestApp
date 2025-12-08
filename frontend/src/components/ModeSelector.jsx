export default function ModeSelector({ onSelectMode }) {
  return (
    <div className="mode-selector">
      <h2>Choose Your Workflow</h2>
      <p className="subtitle">Select how you want to fill your template</p>

      <div className="mode-options">
        <div className="mode-card" onClick={() => onSelectMode('manual')}>
          <div className="mode-icon">✍️</div>
          <h3>Manual Entry</h3>
          <p>Fill template fields manually with your own content</p>
          <ul className="mode-features">
            <li>Direct control over content</li>
            <li>Quick and simple</li>
            <li>No AI required</li>
          </ul>
          <button className="mode-select-btn">Select Manual</button>
        </div>

        <div className="mode-card" onClick={() => onSelectMode('ai')}>
          <div className="mode-icon">🤖</div>
          <h3>AI-Assisted</h3>
          <p>Generate content automatically using AI with reference files</p>
          <ul className="mode-features">
            <li>AI-powered content generation</li>
            <li>Upload reference documents</li>
            <li>Review and edit AI output</li>
          </ul>
          <button className="mode-select-btn ai">Select AI-Assisted</button>
        </div>
      </div>
    </div>
  );
}
