import { useState, useEffect } from 'react';
import { uploadFile, listFiles, deleteFile } from '../services/api';

export default function GlobalFileManager({ onContinue }) {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [deleteConfirm, setDeleteConfirm] = useState(null);

  useEffect(() => {
    loadFiles();
  }, []);

  const loadFiles = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await listFiles();
      setFiles(data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load files');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploading(true);
    setError(null);

    try {
      await uploadFile(file);
      await loadFiles();
      e.target.value = '';
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload file');
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (fileId) => {
    try {
      await deleteFile(fileId);
      setFiles(files.filter(f => f.file_id !== fileId));
      setDeleteConfirm(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete file');
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const getFileIcon = (fileType) => {
    if (fileType.includes('pdf')) return '📄';
    if (fileType.includes('word') || fileType.includes('document')) return '📝';
    if (fileType.includes('image')) return '🖼️';
    if (fileType.includes('excel') || fileType.includes('spreadsheet')) return '📊';
    return '📎';
  };

  if (loading) {
    return <div className="loading">Loading files...</div>;
  }

  return (
    <div className="file-manager">
      <h2>Manage Reference Files</h2>
      <p className="file-manager-description">
        Upload files that AI can use to generate content for your presentation
      </p>

      <div className="file-upload-area">
        <input
          type="file"
          onChange={handleFileUpload}
          disabled={uploading}
          id="file-upload-input"
          className="file-input-hidden"
        />
        <label htmlFor="file-upload-input" className={uploading ? 'disabled' : ''}>
          {uploading ? 'Uploading...' : '+ Upload File'}
        </label>
      </div>

      {error && <div className="error">{error}</div>}

      {files.length > 0 ? (
        <div className="files-list">
          <h3>Uploaded Files ({files.length})</h3>
          {files.map(file => (
            <div key={file.file_id} className="file-card">
              <div className="file-info">
                <span className="file-icon">{getFileIcon(file.file_type)}</span>
                <div className="file-details">
                  <div className="file-name">{file.original_name}</div>
                  <div className="file-meta">
                    {formatFileSize(file.size)} • {formatDate(file.upload_date)}
                  </div>
                </div>
              </div>

              <button
                onClick={() => setDeleteConfirm(file.file_id)}
                className="file-delete-btn"
              >
                Delete
              </button>

              {deleteConfirm === file.file_id && (
                <div className="file-delete-confirm">
                  <p>Delete this file?</p>
                  <div className="confirm-actions">
                    <button
                      onClick={() => handleDelete(file.file_id)}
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
      ) : (
        <div className="empty-files">
          <p>No files uploaded yet</p>
          <p className="empty-hint">Upload files to use with AI-assisted content generation</p>
        </div>
      )}

      <div className="file-manager-actions">
        <button onClick={onContinue} className="continue-btn">
          Continue {files.length > 0 ? `with ${files.length} file(s)` : '(Skip)'}
        </button>
      </div>
    </div>
  );
}
