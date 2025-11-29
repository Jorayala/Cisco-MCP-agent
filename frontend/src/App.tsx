import React from 'react';
import { Header } from './components/Header';
import { Chat } from './components/Chat';
import './styles/index.css';

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <Chat />
    </div>
  );
}

export default App;

