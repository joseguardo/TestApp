import { useState } from 'react';

export default function FieldsForm({ fields, onSubmit }) {
  const [formData, setFormData] = useState({});
  const [filename, setFilename] = useState('');
  const [error, setError] = useState(null);

  const handleFieldChange = (fieldName, value) => {
    setFormData(prev => ({
      ...prev,
      [fieldName]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!filename.trim()) {
      setError('Please enter a filename');
      return;
    }

    // Check if all fields are filled
    const missingFields = fields.filter(f => !formData[f.name]?.trim());
    if (missingFields.length > 0) {
      setError(`Please fill in: ${missingFields.map(f => f.name).join(', ')}`);
      return;
    }

    setError(null);

    // Convert to content array
    const content = fields.map(field => ({
      template: field.template,
      content: formData[field.name] || ''
    }));

    onSubmit(filename, content);
  };

  return (
    <div className="form-section">
      <h2>Step 2: Fill Template Fields</h2>
      <form onSubmit={handleSubmit}>
        <div className="fields-grid">
          {fields.map((field) => (
            <div key={field.name} className="field-group">
              <label htmlFor={field.name}>
                {field.name}
                {field.description && <span className="description">{field.description}</span>}
              </label>
              <textarea
                id={field.name}
                value={formData[field.name] || ''}
                onChange={(e) => handleFieldChange(field.name, e.target.value)}
                placeholder={field.example || 'Enter content...'}
                rows={3}
              />
            </div>
          ))}
        </div>

        <div className="filename-group">
          <label htmlFor="filename">Output Filename</label>
          <input
            type="text"
            id="filename"
            value={filename}
            onChange={(e) => setFilename(e.target.value)}
            placeholder="My Presentation"
          />
        </div>

        {error && <div className="error">{error}</div>}

        <button type="submit" className="submit-btn">
          Generate Presentation
        </button>
      </form>
    </div>
  );
}
