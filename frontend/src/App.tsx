import React, { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { ChatView } from './components/Chat/ChatView';
import { DocumentStudio } from './components/Documents/DocumentStudio';
import { EvaluationDashboard } from './components/Evaluation/EvaluationDashboard';
import { api } from './services/api';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'chat' | 'documents' | 'evaluation'>('chat');
  const [isBackendHealthy, setIsBackendHealthy] = useState<boolean>(true);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        await api.getHealth();
        setIsBackendHealthy(true);
      } catch (e) {
        setIsBackendHealthy(false);
      }
    };
    checkHealth();
    const interval = setInterval(checkHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Header activeTab={activeTab} setActiveTab={setActiveTab} isBackendHealthy={isBackendHealthy} />
      
      <main style={{ flex: 1 }}>
        {activeTab === 'chat' && <ChatView />}
        {activeTab === 'documents' && <DocumentStudio />}
        {activeTab === 'evaluation' && <EvaluationDashboard />}
      </main>
    </div>
  );
};

export default App;
