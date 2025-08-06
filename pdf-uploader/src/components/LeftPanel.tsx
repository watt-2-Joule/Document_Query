// src/components/LeftPanel.tsx
import React, { useState } from 'react';
import axios from 'axios';

interface LeftPanelProps {
  onUploadComplete: (uploadedFiles: string[]) => void;
}

const LeftPanel: React.FC<LeftPanelProps> = ({ onUploadComplete }) => {
  const [files, setFiles] = useState<FileList | null>(null);
  const [uploadedFiles, setUploadedFiles] = useState<string[]>([]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFiles(e.target.files);
  };

  const handleUpload = async () => {
    if (!files) return;
    const formData = new FormData();
    Array.from(files).forEach(file => {
      formData.append('files', file);
    });

    try {
      const res = await axios.post('http://localhost:8000/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      const uploaded = Array.from(files).map(f => f.name);
      setUploadedFiles(prev => [...prev, ...uploaded]);
      onUploadComplete(uploaded);
    } catch (err) {
      console.error('Upload error:', err);
    }
  };

  return (
    <div className="left-panel">
      <h3>Upload Documents</h3>
      <input type="file" multiple onChange={handleFileChange} />
      <button onClick={handleUpload}>Upload</button>
      <div className="uploaded-files">
        {uploadedFiles.map((file, index) => (
        <div key={index} className="file-entry">
        <img src="/pdf-icon.png" alt="PDF Icon" style={{ width: '16px', marginRight: '5px' }} />
        {file}
        </div>
        ))}
      </div>
    </div>
  );
};

export default LeftPanel;
