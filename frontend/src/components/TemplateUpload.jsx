import { useState } from 'react';
import { uploadTemplate } from '../services/api';

export default function TemplateUpload({ onAnalysisComplete }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [saveToLibrary, setSaveToLibrary] = useState(false);
  const [templateName, setTemplateName] = useState('');

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    if (!file.name.endsWith('.pptx') && !file.name.endsWith('.docx')) {
      setError('Please upload a .pptx or .docx file');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const saveName = saveToLibrary && templateName.trim() ? templateName.trim() : null;
      const analysis = await uploadTemplate(file, saveName);
      onAnalysisComplete(analysis);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to analyze template');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="upload-section">
      <h2>Upload New Template</h2>
      <div className="upload-area">
        <input
          type="file"
          accept=".pptx,.docx"
          onChange={handleFileChange}
          disabled={loading}
          id="file-input"
        />
        <label htmlFor="file-input" className={loading ? 'disabled' : ''}>
          {loading ? 'Analyzing...' : 'Choose template file (.pptx or .docx)'}
        </label>
      </div>

      <div className="save-options">
        <label className="checkbox-label">
          <input
            type="checkbox"
            checked={saveToLibrary}
            onChange={(e) => setSaveToLibrary(e.target.checked)}
            disabled={loading}
          />
          <span>Save to library</span>
        </label>

        {saveToLibrary && (
          <input
            type="text"
            value={templateName}
            onChange={(e) => setTemplateName(e.target.value)}
            placeholder="Template name..."
            className="template-name-input"
            disabled={loading}
          />
        )}
      </div>

      {error && <div className="error">{error}</div>}
    </div>
  );
}
