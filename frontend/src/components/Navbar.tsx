import React from 'react';
import type { User } from 'firebase/auth';
import { logout } from '../firebase';
import { 
  Bot, 
  ShoppingBag, 
  UtensilsCrossed, 
  MessageSquare, 
  Settings as SettingsIcon, 
  LogOut,
  Sparkles
} from 'lucide-react';
import type { LucideIcon } from 'lucide-react';

interface Props {
  user: User;
  activeTab: 'dashboard' | 'orders' | 'menu' | 'conversations' | 'settings';
  setActiveTab: (tab: 'dashboard' | 'orders' | 'menu' | 'conversations' | 'settings') => void;
  escalatedCount?: number;
}

interface NavItem {
  id: 'orders' | 'menu' | 'conversations' | 'settings';
  label: string;
  icon: LucideIcon;
  badge?: number;
}

export const Navbar: React.FC<Props> = ({ user, activeTab, setActiveTab, escalatedCount = 0 }) => {
  const navItems: NavItem[] = [
    { id: 'orders', label: 'Live Orders', icon: ShoppingBag },
    { id: 'menu', label: 'Menu Management', icon: UtensilsCrossed },
    { 
      id: 'conversations', 
      label: 'WhatsApp Chats', 
      icon: MessageSquare,
      badge: escalatedCount > 0 ? escalatedCount : undefined 
    },
    { id: 'settings', label: 'Settings', icon: SettingsIcon },
  ];

  return (
    <header className="sticky top-0 z-50 glass-panel border-b border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Brand */}
          <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setActiveTab('dashboard')}>
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-orange-600 to-amber-500 flex items-center justify-center shadow-lg shadow-orange-500/20">
              <Bot className="w-6 h-6 text-white" />
            </div>
            <div>
              <div className="flex items-center space-x-1.5">
                <span className="font-bold text-lg text-white tracking-wide">AIFBAR</span>
                <span className="bg-gradient-to-r from-orange-400 to-amber-400 text-xs font-semibold px-2 py-0.5 rounded-full text-slate-950 flex items-center gap-1">
                  <Sparkles className="w-3 h-3" /> AI WhatsApp
                </span>
              </div>
              <p className="text-xs text-slate-400">Restaurant Order Automation</p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="hidden md:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`flex items-center space-x-2 px-3.5 py-2 rounded-lg text-sm font-medium transition-all ${
                    isActive
                      ? 'bg-orange-500/15 text-orange-400 border border-orange-500/30'
                      : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
                  }`}
                >
                  <Icon className={`w-4 h-4 ${isActive ? 'text-orange-400' : 'text-slate-400'}`} />
                  <span>{item.label}</span>
                  {item.badge !== undefined && (
                    <span className="bg-rose-500 text-white text-xs font-bold px-1.5 py-0.5 rounded-full animate-pulse">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* User Profile & Logout */}
          <div className="flex items-center space-x-3">
            <div className="hidden sm:flex items-center space-x-2 text-right">
              {user.photoURL && (
                <img
                  src={user.photoURL}
                  alt={user.displayName || 'User'}
                  className="w-8 h-8 rounded-full border border-slate-700"
                />
              )}
              <div className="text-xs">
                <p className="font-medium text-slate-200">{user.displayName || 'Restaurant Admin'}</p>
                <p className="text-slate-400 text-[10px] truncate max-w-[120px]">{user.email}</p>
              </div>
            </div>

            <button
              onClick={logout}
              title="Sign out"
              className="p-2 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 border border-transparent hover:border-rose-500/20 transition-all"
            >
              <LogOut className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Mobile Navigation bar */}
        <div className="flex md:hidden border-t border-slate-800 py-2 space-x-1 overflow-x-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap ${
                  isActive
                    ? 'bg-orange-500/15 text-orange-400 border border-orange-500/30'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>
      </div>
    </header>
  );
};
