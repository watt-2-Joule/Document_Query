import React, { useState } from 'react';
import axios from 'axios';

interface RightPanelProps {
  onNewMessage: (message: string) => void;
}

const RightPanel: React.FC<RightPanelProps> = ({ onNewMessage }) => {
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState('');

  const handleQuery = async () => {
    if (!query.trim()) return;

    // Notify App of the new query message
    onNewMessage(query);

    try {
      const res = await axios.post('http://localhost:8000/query', { query });
      setResponse(res.data.response);

      // Also send the response to chat history (optional)
      onNewMessage(`Bot: ${res.data.response}`);
    } catch (err) {
      console.error('Query error:', err);
    }

    setQuery('');
  };

  return (
    <div className="right-panel">
      <header className="header"><strong> Financial Knowledge Assistant</strong></header>
      <div className="query-box">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter your query..."
        />
        <button onClick={handleQuery}>Submit</button>
      </div>
      <div className="response-box">{response}</div>
    </div>
  );
};

export default RightPanel;
