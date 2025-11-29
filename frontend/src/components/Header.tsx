import React from 'react';
import { Network } from 'lucide-react';

export function Header() {
  return (
    <header className="bg-gradient-to-r from-blue-600 to-blue-800 text-white shadow-lg">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Logo and title */}
          <div className="flex items-center space-x-4">
            <div className="flex items-center justify-center w-12 h-12 bg-white rounded-lg">
              <Network className="w-8 h-8 text-blue-600" />
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight">
                Cisco MCP Agent
              </h1>
              <p className="text-blue-100 text-sm">
                AI-Powered Infrastructure Management
              </p>
            </div>
          </div>
          
          {/* Version badge */}
          <div className="flex items-center space-x-3">
            <span className="px-3 py-1 bg-blue-700 rounded-full text-sm font-medium">
              v2.0.0
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}

