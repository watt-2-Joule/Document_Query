// src/App.tsx
import React, { useState } from 'react';
import './App.css';
import LeftPanel from './components/LeftPanel';
import RightPanel from './components/RightPanel';

export interface ChatMessage {
  sender: 'user' | 'ai';
  text: string;
}

function App() {
  const [uploadedFiles, setUploadedFiles] = useState<string[]>([]);
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);

  const handleUploadComplete = (uploaded: string[]) => {
    setUploadedFiles(prev => [...prev, ...uploaded]);
  };

  const handleNewMessage = (message: ChatMessage) => {
    setChatMessages(prev => [...prev, message]);
  };

  return (
    <div className="app-container">
      <LeftPanel
        onUploadComplete={handleUploadComplete}
        chatMessages={chatMessages}
      />
      <RightPanel
        onNewMessage={handleNewMessage}
      />
    </div>
  );
}

export default App;
