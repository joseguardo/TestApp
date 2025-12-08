import { useState, useEffect } from 'react';
import { listTemplates, deleteTemplate } from '../services/api';

export default function TemplateLibrary({ onTemplateSelect }) {
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [deleteConfirm, setDeleteConfirm] = useState(null);

  useEffect(() => {
    loadTemplates();
  }, []);

  const loadTemplates = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await listTemplates();
      setTemplates(data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load templates');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (templateId) => {
    try {
      await deleteTemplate(templateId);
      setTemplates(templates.filter(t => t.id !== templateId));
      setDeleteConfirm(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete template');
    }
  };

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  if (loading) {
    return <div className="loading">Loading templates...</div>;
  }

  if (error) {
    return (
      <div className="library-error">
        <p>{error}</p>
        <button onClick={loadTemplates} className="retry-btn">Retry</button>
      </div>
    );
  }

  if (templates.length === 0) {
    return (
      <div className="empty-library">
        <p>No saved templates yet.</p>
        <p className="empty-hint">Upload a template and save it to get started!</p>
      </div>
    );
  }

  return (
    <div className="template-library">
      <div className="library-header">
        <h3>Saved Templates ({templates.length})</h3>
      </div>

      <div className="templates-grid">
        {templates.map(template => (
          <div key={template.id} className="template-card">
            <div className="template-info">
              <h4>
                {template.name}
                <span className="doc-type-badge">{template.document_type?.toUpperCase() || 'PPTX'}</span>
              </h4>
              <p className="template-filename">{template.original_filename}</p>
              <div className="template-meta">
                <span>{template.fields_count} field{template.fields_count !== 1 ? 's' : ''}</span>
                <span>{template.slide_count} {template.document_type === 'docx' ? 'page' : 'slide'}{template.slide_count !== 1 ? 's' : ''}</span>
                <span className="template-date">{formatDate(template.upload_date)}</span>
              </div>
            </div>

            <div className="template-actions">
              <button
                onClick={() => onTemplateSelect(template.id)}
                className="use-btn"
              >
                Use Template
              </button>
              <button
                onClick={() => setDeleteConfirm(template.id)}
                className="delete-btn"
              >
                Delete
              </button>
            </div>

            {deleteConfirm === template.id && (
              <div className="delete-confirm">
                <p>Delete this template?</p>
                <div className="confirm-actions">
                  <button
                    onClick={() => handleDelete(template.id)}
                    className="confirm-yes"
                  >
                    Yes
                  </button>
                  <button
                    onClick={() => setDeleteConfirm(null)}
                    className="confirm-no"
                  >
                    No
                  </button>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
