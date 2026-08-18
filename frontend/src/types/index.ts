export type OrderStatus = 'received' | 'preparing' | 'on_the_way' | 'ready' | 'delivered' | 'cancelled';
export type DeliveryType = 'pickup' | 'delivery';

export interface OrderExtra {
  name: string;
  price: number; // cents
}

export interface OrderItem {
  item_id: string;
  name: string;
  quantity: number;
  unit_price: number; // cents
  extras?: OrderExtra[];
  subtotal: number; // cents
}

export interface StatusHistoryEntry {
  status: OrderStatus;
  changed_at: string;
  changed_by: 'agent' | 'human';
}

export interface Order {
  id: string;
  restaurant_id: string;
  conversation_id: string;
  customer_phone: string;
  customer_name?: string | null;
  items: OrderItem[];
  delivery_type: DeliveryType;
  delivery_address?: string | null;
  delivery_zone_id?: string | null;
  delivery_fee: number; // cents
  subtotal: number; // cents
  total: number; // cents
  status: OrderStatus;
  status_history?: StatusHistoryEntry[];
  notes?: string | null;
  created_at?: any;
  updated_at?: any;
}

export interface MenuCategory {
  id: string;
  restaurant_id: string;
  name: string;
  display_order: number;
  is_active: boolean;
}

export interface MenuItem {
  id: string;
  restaurant_id: string;
  category_id: string;
  name: string;
  description: string;
  price: number; // cents
  ingredients: string[];
  available_extras: OrderExtra[];
  is_available: boolean;
}

export interface Message {
  role: 'user' | 'assistant' | 'tool';
  content: string;
  tool_name?: string | null;
  timestamp: any;
}

export interface Conversation {
  id: string; // customer_phone
  restaurant_id: string;
  customer_phone: string;
  customer_name?: string | null;
  language: 'es' | 'en';
  status: 'active' | 'escalated' | 'closed';
  messages: Message[];
  last_message_at?: any;
  escalation_reason?: string;
  escalation_summary?: string;
}

export interface BusinessHours {
  open: string;
  close: string;
  is_open: boolean;
}

export interface RestaurantConfig {
  id: string;
  name: string;
  whatsapp_phone_id: string;
  business_hours: Record<string, BusinessHours>;
  min_order_amount: number;
  currency: string;
  fallback_message: string;
}
