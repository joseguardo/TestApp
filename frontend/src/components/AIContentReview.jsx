import { useState } from 'react';
import { regenerateField, refinePrompts } from '../services/api';

export default function AIContentReview({
  templateId,
  generatedContent,
  fields,
  files,
  onComplete,
  onBack
}) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [reviewedFields, setReviewedFields] = useState(
    generatedContent.map(gc => ({
      field_name: gc.field_name,
      content: gc.content,
      approved: gc.status === 'success',
      original_prompt: gc.prompt_used,
      feedback: { rating: null, feedback_text: '' }
    }))
  );
  const [isEditing, setIsEditing] = useState(false);
  const [editedContent, setEditedContent] = useState('');
  const [isRegenerating, setIsRegenerating] = useState(false);
  const [regeneratePrompt, setRegeneratePrompt] = useState('');
  const [showRegenerateForm, setShowRegenerateForm] = useState(false);
  const [fileScope, setFileScope] = useState('global');
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [error, setError] = useState('');
  const [showFeedbackForm, setShowFeedbackForm] = useState(false);
  const [isRefining, setIsRefining] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');

  const currentField = reviewedFields[currentIndex];
  const currentFieldDef = fields.find(f => f.name === currentField.field_name);
  const totalFields = reviewedFields.length;

  const handleEdit = () => {
    setEditedContent(currentField.content);
    setIsEditing(true);
    setError('');
  };

  const handleSaveEdit = () => {
    const updated = [...reviewedFields];
    updated[currentIndex] = {
      ...updated[currentIndex],
      content: editedContent,
      approved: true
    };
    setReviewedFields(updated);
    setIsEditing(false);
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
    setEditedContent('');
  };

  const handleRegenerate = async () => {
    if (!regeneratePrompt.trim()) {
      setError('Please enter a prompt for regeneration');
      return;
    }

    setIsRegenerating(true);
    setError('');

    try {
      const result = await regenerateField(templateId, currentField.field_name, {
        prompt: regeneratePrompt,
        file_scope: fileScope,
        selected_files: fileScope === 'selected' ? selectedFiles : []
      });

      const updated = [...reviewedFields];
      updated[currentIndex] = {
        ...updated[currentIndex],
        content: result.content,
        approved: result.status === 'success'
      };
      setReviewedFields(updated);
      setShowRegenerateForm(false);
      setRegeneratePrompt('');

    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to regenerate content');
    } finally {
      setIsRegenerating(false);
    }
  };

  const handleNext = () => {
    if (currentIndex < totalFields - 1) {
      setCurrentIndex(currentIndex + 1);
      setIsEditing(false);
      setShowRegenerateForm(false);
      setError('');
    }
  };

  const handlePrevious = () => {
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1);
      setIsEditing(false);
      setShowRegenerateForm(false);
      setError('');
    }
  };

  const handleComplete = () => {
    // Convert to format expected by presentation generation
    const finalContent = reviewedFields.map(rf => ({
      template: fields.find(f => f.name === rf.field_name)?.template || rf.field_name,
      content: rf.content
    }));
    onComplete(finalContent);
  };

  const handleFileSelection = (fileId, isSelected) => {
    setSelectedFiles(prev =>
      isSelected ? [...prev, fileId] : prev.filter(id => id !== fileId)
    );
  };

  const handleFeedbackRating = (rating) => {
    const updated = [...reviewedFields];
    updated[currentIndex] = {
      ...updated[currentIndex],
      feedback: {
        ...updated[currentIndex].feedback,
        rating: rating
      }
    };
    setReviewedFields(updated);
    setShowFeedbackForm(true);
  };

  const handleFeedbackTextChange = (text) => {
    const updated = [...reviewedFields];
    updated[currentIndex] = {
      ...updated[currentIndex],
      feedback: {
        ...updated[currentIndex].feedback,
        feedback_text: text
      }
    };
    setReviewedFields(updated);
  };

  const handleAutoImprovePrompts = async () => {
    // Collect fields with negative feedback
    const fieldsToRefine = reviewedFields.filter(
      field => field.feedback.rating === 'negative'
    ).slice(0, 5); // Limit to 5 fields

    if (fieldsToRefine.length === 0) {
      setError('No fields with feedback to refine. Please provide feedback first.');
      setSuccessMessage('');
      return;
    }

    setIsRefining(true);
    setError('');
    setSuccessMessage('');

    try {
      const refinements = fieldsToRefine.map(field => ({
        field_name: field.field_name,
        original_prompt: field.original_prompt,
        generated_content: field.content,
        feedback: {
          rating: field.feedback.rating,
          feedback_text: field.feedback.feedback_text || null
        }
      }));

      const response = await refinePrompts(templateId, { refinements });

      // Show success message
      if (response.total_refined > 0) {
        setSuccessMessage(
          `Successfully refined ${response.total_refined} prompt${response.total_refined > 1 ? 's' : ''}! ` +
          `Your prompts have been automatically updated. You can review them by going back to the Prompt Definition step.`
        );

        // Auto-hide success message after 8 seconds
        setTimeout(() => setSuccessMessage(''), 8000);
      }

      if (response.total_failed > 0) {
        setError(`Failed to refine ${response.total_failed} prompts. Check console for details.`);
        console.error('Refinement failures:', response.results.filter(r => r.status === 'failed'));
      }

    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to refine prompts');
    } finally {
      setIsRefining(false);
    }
  };

  return (
    <div className="ai-content-review">
      <h2>Review AI-Generated Content</h2>
      <p className="subtitle">Review and edit each field before generating the presentation</p>

      {successMessage && <div className="refinement-success">{successMessage}</div>}
      {error && <div className="error-message">{error}</div>}

      <div className="review-progress">
        <span className="review-count">
          Field {currentIndex + 1} of {totalFields}
        </span>
        <div className="progress-dots">
          {reviewedFields.map((_, index) => (
            <span
              key={index}
              className={`dot ${index === currentIndex ? 'active' : ''} ${reviewedFields[index].approved ? 'approved' : 'pending'}`}
            />
          ))}
        </div>
      </div>

      <div className="field-review-card">
        {/* Field Navigation */}
        <div className="field-navigation">
          <button
            onClick={handlePrevious}
            disabled={currentIndex === 0}
            className="nav-btn prev-btn"
          >
            ← Previous Field
          </button>
          <span className="field-counter">
            {currentIndex + 1} / {totalFields}
          </span>
          {currentIndex < totalFields - 1 ? (
            <button onClick={handleNext} className="nav-btn next-btn">
              Next Field →
            </button>
          ) : (
            <button onClick={handleComplete} className="nav-btn complete-field-btn">
              Complete ✓
            </button>
          )}
        </div>

        <div className="field-info">
          <h3>{currentField.field_name}</h3>
          {currentFieldDef?.description && (
            <p className="field-description">{currentFieldDef.description}</p>
          )}
          {currentFieldDef?.example && (
            <p className="field-example">Example: {currentFieldDef.example}</p>
          )}
        </div>

        <div className="content-section">
          <label>Generated Content:</label>
          {!isEditing ? (
            <div className="content-display">
              <p>{currentField.content}</p>
            </div>
          ) : (
            <textarea
              value={editedContent}
              onChange={(e) => setEditedContent(e.target.value)}
              rows={8}
              className="content-edit-textarea"
            />
          )}
        </div>

        {/* Feedback Section */}
        {!isEditing && (
          <div className="feedback-section">
            <label>How do you feel about this content?</label>
            <div className="feedback-buttons">
              <button
                onClick={() => handleFeedbackRating('positive')}
                className={`feedback-btn ${currentField.feedback.rating === 'positive' ? 'active positive' : ''}`}
              >
                👍 Good
              </button>
              <button
                onClick={() => handleFeedbackRating('negative')}
                className={`feedback-btn ${currentField.feedback.rating === 'negative' ? 'active negative' : ''}`}
              >
                👎 Needs Work
              </button>
            </div>

            {showFeedbackForm && currentField.feedback.rating && (
              <div className="feedback-text-section">
                <label>What could be improved? (Optional)</label>
                <textarea
                  value={currentField.feedback.feedback_text || ''}
                  onChange={(e) => handleFeedbackTextChange(e.target.value)}
                  placeholder="e.g., Too technical, needs simpler language, more detail needed..."
                  rows={3}
                  className="feedback-textarea"
                />
              </div>
            )}
          </div>
        )}

        <div className="review-actions">
          {!isEditing ? (
            <>
              <button onClick={handleEdit} className="edit-btn">
                Edit Content
              </button>
              <button
                onClick={() => setShowRegenerateForm(!showRegenerateForm)}
                className="regenerate-btn"
              >
                {showRegenerateForm ? 'Cancel Regenerate' : 'Regenerate with AI'}
              </button>
            </>
          ) : (
            <>
              <button onClick={handleSaveEdit} className="save-btn">
                Save Changes
              </button>
              <button onClick={handleCancelEdit} className="cancel-edit-btn">
                Cancel
              </button>
            </>
          )}
        </div>

        {showRegenerateForm && (
          <div className="regenerate-form">
            <h4>Regenerate Content</h4>
            <textarea
              value={regeneratePrompt}
              onChange={(e) => setRegeneratePrompt(e.target.value)}
              placeholder="Enter a new prompt to regenerate this field..."
              rows={4}
              className="regenerate-prompt-textarea"
            />

            <div className="file-scope-selector">
              <label>Reference Files:</label>
              <div className="radio-group">
                <label className="radio-label">
                  <input
                    type="radio"
                    value="global"
                    checked={fileScope === 'global'}
                    onChange={() => setFileScope('global')}
                  />
                  <span>Use all files</span>
                </label>
                <label className="radio-label">
                  <input
                    type="radio"
                    value="selected"
                    checked={fileScope === 'selected'}
                    onChange={() => setFileScope('selected')}
                  />
                  <span>Select specific files</span>
                </label>
              </div>

              {fileScope === 'selected' && (
                <div className="file-selection">
                  {files.length === 0 ? (
                    <p className="no-files-message">No files uploaded</p>
                  ) : (
                    files.map(file => (
                      <label key={file.file_id} className="file-checkbox">
                        <input
                          type="checkbox"
                          checked={selectedFiles.includes(file.file_id)}
                          onChange={(e) => handleFileSelection(file.file_id, e.target.checked)}
                        />
                        <span>{file.original_name}</span>
                      </label>
                    ))
                  )}
                </div>
              )}
            </div>

            <button
              onClick={handleRegenerate}
              disabled={isRegenerating}
              className="regenerate-submit-btn"
            >
              {isRegenerating ? 'Regenerating...' : 'Regenerate'}
            </button>
          </div>
        )}
      </div>

      <div className="bottom-actions">
        <button onClick={onBack} className="secondary-action-btn">
          ← Back to Prompts
        </button>
        <button
          onClick={handleAutoImprovePrompts}
          disabled={isRefining || reviewedFields.filter(f => f.feedback.rating === 'negative').length === 0}
          className="primary-action-btn"
          title="Auto-improve prompts based on your feedback"
        >
          {isRefining ? '✨ Refining Prompts...' : '✨ Auto-Improve Prompts'}
        </button>
      </div>
    </div>
  );
}
