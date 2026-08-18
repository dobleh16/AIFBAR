import React from 'react';
import type { Order, OrderStatus } from '../types';
import { StatusBadge } from './StatusBadge';
import { Phone, MapPin, ShoppingBag, ArrowRight, XCircle, Clock } from 'lucide-react';

interface Props {
  order: Order;
  onUpdateStatus: (orderId: string, nextStatus: OrderStatus) => void;
}

const nextStatusMap: Record<OrderStatus, OrderStatus | null> = {
  received: 'preparing',
  preparing: 'on_the_way',
  on_the_way: 'delivered',
  ready: 'delivered',
  delivered: null,
  cancelled: null,
};

const nextStatusLabel: Record<OrderStatus, string> = {
  received: 'Start Preparing 👨‍🍳',
  preparing: 'Mark On the Way 🛵',
  on_the_way: 'Mark Delivered ✅',
  ready: 'Mark Picked Up ✅',
  delivered: 'Completed',
  cancelled: 'Cancelled',
};

export const OrderCard: React.FC<Props> = ({ order, onUpdateStatus }) => {
  const nextStatus = nextStatusMap[order.status];

  const formatPrice = (cents: number) => {
    return `$${(cents / 100).toFixed(2)}`;
  };

  const formattedDate = order.created_at
    ? new Date(
        order.created_at.seconds
          ? order.created_at.seconds * 1000
          : order.created_at
      ).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    : 'Just now';

  return (
    <div className="glass-card rounded-xl p-5 flex flex-col justify-between space-y-4">
      {/* Header */}
      <div>
        <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-3">
          <div className="flex items-center space-x-2">
            <span className="font-mono text-sm font-bold text-orange-400">
              #{order.id.slice(0, 8).toUpperCase()}
            </span>
            <span className="text-xs text-slate-500 flex items-center gap-1">
              <Clock className="w-3 h-3" /> {formattedDate}
            </span>
          </div>
          <StatusBadge status={order.status} size="sm" />
        </div>

        {/* Customer Info */}
        <div className="space-y-1.5 mb-3 text-sm">
          <div className="flex items-center space-x-2 text-slate-200 font-medium">
            <Phone className="w-4 h-4 text-slate-400" />
            <span>{order.customer_name || 'WhatsApp Customer'}</span>
            <span className="text-xs text-slate-400">({order.customer_phone})</span>
          </div>

          <div className="flex items-start space-x-2 text-xs text-slate-300">
            <MapPin className="w-4 h-4 text-orange-400 shrink-0 mt-0.5" />
            <div>
              <span className="font-semibold capitalize">{order.delivery_type}:</span>{' '}
              {order.delivery_type === 'delivery'
                ? order.delivery_address || 'Address not specified'
                : 'Pickup at restaurant'}
            </div>
          </div>
        </div>

        {/* Order Items */}
        <div className="bg-slate-900/60 rounded-lg p-3 space-y-2 border border-slate-800/80">
          <div className="flex items-center space-x-1 text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            <ShoppingBag className="w-3.5 h-3.5" />
            <span>Items Ordered</span>
          </div>
          {order.items.map((item, idx) => (
            <div key={idx} className="flex justify-between items-start text-xs border-b border-slate-800/40 pb-1.5 last:border-0 last:pb-0">
              <div>
                <span className="font-bold text-white mr-1.5">{item.quantity}x</span>
                <span className="text-slate-200">{item.name}</span>
                {item.extras && item.extras.length > 0 && (
                  <div className="text-[10px] text-slate-400 pl-4">
                    + {item.extras.map(e => e.name).join(', ')}
                  </div>
                )}
              </div>
              <span className="font-mono text-slate-300">{formatPrice(item.subtotal)}</span>
            </div>
          ))}
        </div>

        {/* Notes if present */}
        {order.notes && (
          <div className="mt-2 text-xs text-amber-300/80 bg-amber-500/10 border border-amber-500/20 p-2 rounded-md">
            <strong>Note:</strong> {order.notes}
          </div>
        )}
      </div>

      {/* Footer & Actions */}
      <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between">
        <div>
          <span className="text-xs text-slate-400 block">Total Amount</span>
          <span className="text-lg font-bold text-emerald-400 font-mono">
            {formatPrice(order.total)}
          </span>
        </div>

        <div className="flex items-center space-x-2">
          {order.status !== 'delivered' && order.status !== 'cancelled' && (
            <button
              onClick={() => onUpdateStatus(order.id, 'cancelled')}
              title="Cancel Order"
              className="p-2 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 border border-slate-800 transition"
            >
              <XCircle className="w-4 h-4" />
            </button>
          )}

          {nextStatus && (
            <button
              onClick={() => onUpdateStatus(order.id, nextStatus)}
              className="flex items-center space-x-1.5 bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-medium text-xs px-3 py-2 rounded-lg shadow-md shadow-orange-500/20 transition-all hover:scale-[1.02]"
            >
              <span>{nextStatusLabel[order.status]}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
