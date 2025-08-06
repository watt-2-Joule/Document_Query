// src/QueryForm.tsx
import React, { useState } from 'react';
import axios from 'axios';

const models = ['groq', 'openai', 'huggingface', 'google'];

const QueryForm: React.FC = () => {
  const [query, setQuery] = useState('');
  const [model, setModel] = useState(models[0]);
  const [response, setResponse] = useState<string | null>(null);

  const handleSubmit = async () => {
    if (!query) {
      alert('Enter a query');
      return;
    }

    try {
      const res = await axios.post('http://localhost:8000/query', {
        query,
        model
      });
      setResponse(res.data.response);
    } catch (error: any) {
      setResponse('❌ Query failed: ' + error.message);
    }
  };

  return (
    <div>
      <h2>🔍 Query Vector DB</h2>
      <textarea
        rows={3}
        value={query}
        onChange={e => setQuery(e.target.value)}
        placeholder="Enter your query..."
        style={{ width: '100%' }}
      />
      <br />
      <label>Select Model: </label>
      <select value={model} onChange={e => setModel(e.target.value)}>
        {models.map(m => (
          <option key={m} value={m}>
            {m}
          </option>
        ))}
      </select>
      <br />
      <button onClick={handleSubmit}>Submit Query</button>
      {response && (
        <pre style={{ background: '#f6f6f6', padding: '1rem', marginTop: '1rem' }}>
          {response}
        </pre>
      )}
    </div>
  );
};

export default QueryForm;
