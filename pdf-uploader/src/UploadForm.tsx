// src/UploadForm.tsx
import React, { useState } from 'react';
import axios from 'axios';

const UploadForm: React.FC = () => {
  const [files, setFiles] = useState<FileList | null>(null);
  const [message, setMessage] = useState('');

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFiles(e.target.files);
  };

  const handleUpload = async () => {
    if (!files || files.length === 0) {
      setMessage('Please select at least one file.');
      return;
    }

    const uploadPromises = Array.from(files).map(async (file) => {
      const formData = new FormData();
      formData.append('file', file);

      try {
        const response = await axios.post('http://localhost:8000/upload', formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        });
        return `${file.name}: ✅ ${response.data.message}`;
      } catch (error: any) {
        return `${file.name}: ❌ ${error.response?.data?.detail || 'Upload failed'}`;
      }
    });

    const results = await Promise.all(uploadPromises);
    setMessage(results.join('\n'));
  };

  return (
    <div style={{ padding: '20px' }}>
      <h2>📄 Upload PDF Files</h2>
      <input type="file" multiple accept="application/pdf" onChange={handleFileChange} />
      <br /><br />
      <button onClick={handleUpload}>Upload</button>
      <pre style={{ whiteSpace: 'pre-wrap', marginTop: '10px' }}>{message}</pre>
    </div>
  );
};

export default UploadForm;
