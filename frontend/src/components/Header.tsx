import React from 'react';
import { Network, Sun, Moon, MessageSquare, BarChart2, Shield } from 'lucide-react';

export type ActiveView = 'chat' | 'dashboard' | 'audit';

interface HeaderProps {
  isDark: boolean;
  onToggle: () => void;
  activeView: ActiveView;
  onViewChange: (view: ActiveView) => void;
}

export function Header({ isDark, onToggle, activeView, onViewChange }: HeaderProps) {
  return (
    <header className="bg-gradient-to-r from-blue-600 to-blue-800 dark:from-gray-900 dark:to-gray-800 text-white shadow-lg">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Logo and title */}
          <div className="flex items-center space-x-4">
            <div className="flex items-center justify-center w-12 h-12 bg-white dark:bg-gray-700 rounded-lg">
              <Network className="w-8 h-8 text-blue-600 dark:text-blue-400" />
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight">
                Cisco MCP Agent
              </h1>
              <p className="text-blue-100 dark:text-gray-400 text-sm">
                AI-Powered Infrastructure Management
              </p>
            </div>
          </div>

          {/* Navigation tabs */}
          <div className="flex items-center gap-1 bg-blue-700/50 dark:bg-gray-700/50 rounded-lg p-1">
            <button
              onClick={() => onViewChange('chat')}
              className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                activeView === 'chat'
                  ? 'bg-white text-blue-700 dark:bg-gray-600 dark:text-white shadow'
                  : 'text-blue-100 dark:text-gray-300 hover:bg-blue-600/50 dark:hover:bg-gray-600/50'
              }`}
            >
              <MessageSquare className="w-4 h-4" />
              Chat
            </button>
            <button
              onClick={() => onViewChange('dashboard')}
              className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                activeView === 'dashboard'
                  ? 'bg-white text-blue-700 dark:bg-gray-600 dark:text-white shadow'
                  : 'text-blue-100 dark:text-gray-300 hover:bg-blue-600/50 dark:hover:bg-gray-600/50'
              }`}
            >
              <BarChart2 className="w-4 h-4" />
              Forecasts
            </button>
            <button
              onClick={() => onViewChange('audit')}
              className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                activeView === 'audit'
                  ? 'bg-white text-blue-700 dark:bg-gray-600 dark:text-white shadow'
                  : 'text-blue-100 dark:text-gray-300 hover:bg-blue-600/50 dark:hover:bg-gray-600/50'
              }`}
            >
              <Shield className="w-4 h-4" />
              Audit
            </button>
          </div>

          {/* Controls */}
          <div className="flex items-center space-x-3">
            <span className="px-3 py-1 bg-blue-700 dark:bg-gray-700 rounded-full text-sm font-medium">
              v2.0.0
            </span>
            <button
              onClick={onToggle}
              aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
              className="p-2 rounded-full bg-blue-700 dark:bg-gray-700 hover:bg-blue-500 dark:hover:bg-gray-600 transition-colors"
            >
              {isDark ? (
                <Sun className="w-4 h-4 text-yellow-300" />
              ) : (
                <Moon className="w-4 h-4 text-white" />
              )}
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
