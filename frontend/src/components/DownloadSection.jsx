import { getDownloadUrl } from '../services/api';

export default function DownloadSection({ presentationId, filename, onReset }) {
  const downloadUrl = getDownloadUrl(presentationId);

  return (
    <div className="download-section">
      <h2>Step 3: Download</h2>
      <div className="success-message">
        <svg className="checkmark" viewBox="0 0 24 24">
          <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41L9 16.17z"/>
        </svg>
        <p>Document generated successfully!</p>
      </div>

      <a href={downloadUrl} download={filename} className="download-btn">
        Download {filename}
      </a>

      <button onClick={onReset} className="reset-btn">
        Create Another
      </button>
    </div>
  );
}
