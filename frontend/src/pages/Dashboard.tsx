import React from 'react';
import type { Order, Conversation } from '../types';
import { ShoppingBag, DollarSign, Clock, AlertTriangle, TrendingUp, ChefHat, Bike } from 'lucide-react';
import { StatusBadge } from '../components/StatusBadge';

interface Props {
  orders: Order[];
  conversations: Conversation[];
  onNavigate: (tab: 'orders' | 'menu' | 'conversations' | 'settings') => void;
}

export const Dashboard: React.FC<Props> = ({ orders, conversations, onNavigate }) => {
  const activeOrders = orders.filter(o => o.status !== 'delivered' && o.status !== 'cancelled');
  const escalatedChats = conversations.filter(c => c.status === 'escalated');

  const totalSalesCents = orders
    .filter(o => o.status !== 'cancelled')
    .reduce((sum, o) => sum + o.total, 0);

  const preparingCount = orders.filter(o => o.status === 'preparing').length;
  const onTheWayCount = orders.filter(o => o.status === 'on_the_way').length;

  return (
    <div className="space-y-6">
      {/* Top Welcome Banner */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800 bg-gradient-to-r from-slate-900/90 via-slate-900/60 to-orange-950/20">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
          <div>
            <h1 className="text-2xl font-bold text-white tracking-tight">
              Restaurant Overview & Realtime Feed
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              WhatsApp AI Agent is active and taking customer orders 🤖
            </p>
          </div>
          <div className="flex items-center space-x-3">
            <button
              onClick={() => onNavigate('orders')}
              className="bg-orange-500 hover:bg-orange-600 text-white px-4 py-2 rounded-xl text-sm font-semibold shadow-lg shadow-orange-500/20 transition-all flex items-center space-x-2"
            >
              <ShoppingBag className="w-4 h-4" />
              <span>View Live Orders ({activeOrders.length})</span>
            </button>
          </div>
        </div>
      </div>

      {/* Escalation Alert if any */}
      {escalatedChats.length > 0 && (
        <div className="bg-rose-500/10 border border-rose-500/30 p-4 rounded-xl flex items-center justify-between">
          <div className="flex items-center space-x-3 text-rose-300">
            <AlertTriangle className="w-5 h-5 text-rose-400 shrink-0" />
            <div>
              <p className="text-sm font-bold">
                {escalatedChats.length} customer chat{escalatedChats.length > 1 ? 's' : ''} require human assistance!
              </p>
              <p className="text-xs text-rose-300/80">
                The AI bot escalated a conversation due to customer request or issue.
              </p>
            </div>
          </div>
          <button
            onClick={() => onNavigate('conversations')}
            className="bg-rose-500 hover:bg-rose-600 text-white text-xs font-semibold px-3 py-1.5 rounded-lg transition"
          >
            Take Over Chat
          </button>
        </div>
      )}

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Active Orders Metric */}
        <div className="glass-card p-5 rounded-xl flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Active Orders</p>
            <p className="text-3xl font-extrabold text-white mt-1">{activeOrders.length}</p>
            <p className="text-xs text-orange-400 mt-1 flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" /> In progress right now
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-orange-500/10 border border-orange-500/20 flex items-center justify-center text-orange-400">
            <ShoppingBag className="w-6 h-6" />
          </div>
        </div>

        {/* Total Sales Metric */}
        <div className="glass-card p-5 rounded-xl flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Total Sales Today</p>
            <p className="text-3xl font-extrabold text-emerald-400 mt-1 font-mono">
              ${(totalSalesCents / 100).toFixed(2)}
            </p>
            <p className="text-xs text-emerald-400/80 mt-1 flex items-center gap-1">
              <TrendingUp className="w-3.5 h-3.5" /> {orders.length} total orders
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
            <DollarSign className="w-6 h-6" />
          </div>
        </div>

        {/* Kitchen Status Metric */}
        <div className="glass-card p-5 rounded-xl flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Kitchen Preparing</p>
            <p className="text-3xl font-extrabold text-blue-400 mt-1">{preparingCount}</p>
            <p className="text-xs text-slate-400 mt-1 flex items-center gap-1">
              <ChefHat className="w-3.5 h-3.5 text-blue-400" /> Cooking orders
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
            <ChefHat className="w-6 h-6" />
          </div>
        </div>

        {/* Delivery Status Metric */}
        <div className="glass-card p-5 rounded-xl flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">On Delivery</p>
            <p className="text-3xl font-extrabold text-purple-400 mt-1">{onTheWayCount}</p>
            <p className="text-xs text-slate-400 mt-1 flex items-center gap-1">
              <Bike className="w-3.5 h-3.5 text-purple-400" /> Couriers en route
            </p>
          </div>
          <div className="w-12 h-12 rounded-xl bg-purple-500/10 border border-purple-500/20 flex items-center justify-center text-purple-400">
            <Bike className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Recent Orders List Preview */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
        <div className="flex justify-between items-center">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <ShoppingBag className="w-5 h-5 text-orange-400" />
            <span>Recent Orders</span>
          </h2>
          <button
            onClick={() => onNavigate('orders')}
            className="text-xs font-semibold text-orange-400 hover:text-orange-300"
          >
            View All →
          </button>
        </div>

        {orders.length === 0 ? (
          <div className="text-center py-8 text-slate-500 text-sm">
            No orders received yet today. Connect your WhatsApp number in Settings!
          </div>
        ) : (
          <div className="divide-y divide-slate-800">
            {orders.slice(0, 5).map(order => (
              <div key={order.id} className="py-3 flex items-center justify-between text-sm">
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="font-mono font-bold text-orange-400">
                      #{order.id.slice(0, 8).toUpperCase()}
                    </span>
                    <span className="text-slate-300 font-medium">
                      {order.customer_name || order.customer_phone}
                    </span>
                  </div>
                  <p className="text-xs text-slate-400 mt-0.5">
                    {order.items.map(i => `${i.quantity}x ${i.name}`).join(', ')}
                  </p>
                </div>

                <div className="flex items-center space-x-4">
                  <span className="font-mono font-bold text-emerald-400">
                    ${(order.total / 100).toFixed(2)}
                  </span>
                  <StatusBadge status={order.status} size="sm" />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
