import { useState, useEffect } from 'react';
import { generateAllFields } from '../services/api';

export default function GenerationProgress({
  templateId,
  totalFields,
  onComplete,
  onCancel
}) {
  const [currentField, setCurrentField] = useState(0);
  const [status, setStatus] = useState('Initializing...');
  const [results, setResults] = useState([]);
  const [error, setError] = useState('');
  const [cancelled, setCancelled] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);

  useEffect(() => {
    if (cancelled || isGenerating) return;

    const startGeneration = async () => {
      setIsGenerating(true);
      try {
        setStatus('Generating AI content for all fields...');
        setCurrentField(1);

        // Call the API to generate all fields
        const generatedResults = await generateAllFields(templateId);

        // Update results progressively
        setResults(generatedResults);
        setCurrentField(generatedResults.length);
        setStatus('Generation complete!');

        // Call onComplete with the results
        if (onComplete) {
          onComplete(generatedResults);
        }

      } catch (err) {
        setError(err.response?.data?.detail || 'Generation failed');
        setStatus('Generation failed');
      } finally {
        setIsGenerating(false);
      }
    };

    startGeneration();
  }, [templateId, cancelled, isGenerating, onComplete]);

  const handleCancel = () => {
    setCancelled(true);
    if (onCancel) {
      onCancel();
    }
  };

  const progressPercentage = totalFields > 0 ? (results.length / totalFields) * 100 : 0;

  return (
    <div className="generation-progress">
      <h2>Generating Content</h2>

      {error && <div className="error-message">{error}</div>}

      <div className="progress-container">
        <div className="progress-bar-wrapper">
          <div
            className="progress-bar-fill"
            style={{ width: `${progressPercentage}%` }}
          />
        </div>

        <div className="progress-stats">
          <span className="progress-text">{status}</span>
          <span className="progress-count">
            {results.length} of {totalFields} fields
          </span>
        </div>

        <div className="progress-percentage">
          {Math.round(progressPercentage)}%
        </div>
      </div>

      {results.length > 0 && (
        <div className="generation-results-preview">
          <h3>Generated Fields:</h3>
          <div className="results-list">
            {results.map((result, index) => (
              <div
                key={index}
                className={`result-item ${result.status === 'failed' ? 'failed' : 'success'}`}
              >
                <span className="result-icon">
                  {result.status === 'success' ? '✓' : '✗'}
                </span>
                <span className="result-field-name">{result.field_name}</span>
                {result.status === 'failed' && (
                  <span className="result-error">{result.error_message}</span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {!cancelled && isGenerating && (
        <button onClick={handleCancel} className="cancel-btn">
          Cancel Generation
        </button>
      )}

      {cancelled && (
        <p className="cancelled-message">Generation cancelled by user</p>
      )}

      {!isGenerating && results.length > 0 && !cancelled && (
        <div className="button-group">
          <button onClick={() => onComplete(results)} className="primary-button">
            Continue to Review
          </button>
        </div>
      )}
    </div>
  );
}
