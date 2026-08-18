import React, { useState } from 'react';
import type { Order, OrderStatus } from '../types';
import { OrderCard } from '../components/OrderCard';
import { ShoppingBag, Filter, Search } from 'lucide-react';

interface Props {
  orders: Order[];
  onUpdateStatus: (orderId: string, nextStatus: OrderStatus) => void;
}

export const OrdersPage: React.FC<Props> = ({ orders, onUpdateStatus }) => {
  const [filter, setFilter] = useState<'all' | 'active' | 'completed'>('active');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredOrders = orders.filter(order => {
    // Filter tab
    if (filter === 'active' && (order.status === 'delivered' || order.status === 'cancelled')) {
      return false;
    }
    if (filter === 'completed' && order.status !== 'delivered' && order.status !== 'cancelled') {
      return false;
    }

    // Search query
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      const matchId = order.id.toLowerCase().includes(q);
      const matchName = (order.customer_name || '').toLowerCase().includes(q);
      const matchPhone = order.customer_phone.includes(q);
      const matchItems = order.items.some(i => i.name.toLowerCase().includes(q));
      return matchId || matchName || matchPhone || matchItems;
    }

    return true;
  });

  return (
    <div className="space-y-6">
      {/* Header controls */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            <ShoppingBag className="w-6 h-6 text-orange-400" />
            <span>Live Order Management</span>
          </h1>
          <p className="text-slate-400 text-xs mt-1">
            Realtime Firestore Sync • Updates instantly as WhatsApp bot registers orders
          </p>
        </div>

        {/* Filters and search */}
        <div className="flex items-center space-x-3 w-full sm:w-auto">
          {/* Search Input */}
          <div className="relative flex-1 sm:w-64">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search by order #, phone, item..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              className="w-full bg-slate-900/80 border border-slate-800 rounded-xl pl-9 pr-4 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-orange-500 transition"
            />
          </div>

          {/* Filter Tabs */}
          <div className="bg-slate-900/80 border border-slate-800 p-1 rounded-xl flex space-x-1">
            {(['active', 'completed', 'all'] as const).map(tab => (
              <button
                key={tab}
                onClick={() => setFilter(tab)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold capitalize transition ${
                  filter === tab
                    ? 'bg-orange-500 text-white shadow-md'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Orders Grid */}
      {filteredOrders.length === 0 ? (
        <div className="glass-panel rounded-2xl p-12 text-center space-y-3">
          <div className="w-12 h-12 rounded-full bg-slate-800 flex items-center justify-center mx-auto text-slate-400">
            <Filter className="w-6 h-6" />
          </div>
          <h3 className="text-base font-bold text-white">No orders found</h3>
          <p className="text-slate-400 text-xs max-w-sm mx-auto">
            {searchQuery
              ? `No orders matching "${searchQuery}"`
              : filter === 'active'
              ? 'No active orders in progress right now.'
              : 'No completed or historical orders found.'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {filteredOrders.map(order => (
            <OrderCard key={order.id} order={order} onUpdateStatus={onUpdateStatus} />
          ))}
        </div>
      )}
    </div>
  );
};
