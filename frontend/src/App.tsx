import { useState, useEffect } from 'react';
import { onAuthStateChanged } from 'firebase/auth';
import type { User } from 'firebase/auth';
import { collection, onSnapshot, query, orderBy, doc, updateDoc, setDoc, deleteDoc, addDoc } from 'firebase/firestore';
import { auth, db } from './firebase';

import { Navbar } from './components/Navbar';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { OrdersPage } from './pages/OrdersPage';
import { MenuPage } from './pages/MenuPage';
import { ConversationsPage } from './pages/ConversationsPage';
import { SettingsPage } from './pages/SettingsPage';

import type { Order, MenuCategory, MenuItem, Conversation, RestaurantConfig, OrderStatus } from './types';

export function App() {
  const [user, setUser] = useState<User | null>(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'dashboard' | 'orders' | 'menu' | 'conversations' | 'settings'>('dashboard');

  // Realtime Firestore state
  const [orders, setOrders] = useState<Order[]>([]);
  const [categories, setCategories] = useState<MenuCategory[]>([]);
  const [items, setItems] = useState<MenuItem[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [config, setConfig] = useState<RestaurantConfig | null>(null);

  // Firebase Auth listener
  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, currentUser => {
      setUser(currentUser);
      setAuthLoading(false);
    });
    return () => unsubscribe();
  }, []);

  // Realtime Firestore listeners for authenticated restaurant owner
  useEffect(() => {
    if (!user) return;
    const restaurantId = user.uid;

    // 1. Orders Realtime Listener
    const ordersRef = collection(db, 'restaurants', restaurantId, 'orders');
    const qOrders = query(ordersRef, orderBy('created_at', 'desc'));
    const unsubOrders = onSnapshot(qOrders, snapshot => {
      const liveOrders: Order[] = [];
      snapshot.forEach(d => {
        liveOrders.push({ id: d.id, ...d.data() } as Order);
      });
      setOrders(liveOrders);
    }, err => {
      console.warn("Firestore orders listener fallback:", err.message);
    });

    // 2. Menu Categories Listener
    const catRef = collection(db, 'restaurants', restaurantId, 'menu_categories');
    const unsubCat = onSnapshot(catRef, snapshot => {
      const liveCats: MenuCategory[] = [];
      snapshot.forEach(d => {
        liveCats.push({ id: d.id, ...d.data() } as MenuCategory);
      });
      setCategories(liveCats);
    });

    // 3. Menu Items Listener
    const itemsRef = collection(db, 'restaurants', restaurantId, 'menu_items');
    const unsubItems = onSnapshot(itemsRef, snapshot => {
      const liveItems: MenuItem[] = [];
      snapshot.forEach(d => {
        liveItems.push({ id: d.id, ...d.data() } as MenuItem);
      });
      setItems(liveItems);
    });

    // 4. Conversations Listener
    const convRef = collection(db, 'restaurants', restaurantId, 'conversations');
    const unsubConv = onSnapshot(convRef, snapshot => {
      const liveConv: Conversation[] = [];
      snapshot.forEach(d => {
        liveConv.push({ id: d.id, ...d.data() } as Conversation);
      });
      setConversations(liveConv);
    });

    // 5. Config Listener
    const configDocRef = doc(db, 'restaurants', restaurantId);
    const unsubConfig = onSnapshot(configDocRef, snapshot => {
      if (snapshot.exists()) {
        setConfig({ id: snapshot.id, ...snapshot.data() } as RestaurantConfig);
      }
    });

    return () => {
      unsubOrders();
      unsubCat();
      unsubItems();
      unsubConv();
      unsubConfig();
    };
  }, [user]);

  // Order Status Update Action
  const handleUpdateOrderStatus = async (orderId: string, nextStatus: OrderStatus) => {
    if (!user) return;
    try {
      const orderRef = doc(db, 'restaurants', user.uid, 'orders', orderId);
      await updateDoc(orderRef, {
        status: nextStatus,
        updated_at: new Date().toISOString(),
      });
    } catch (err) {
      console.error("Failed to update order status:", err);
      // Fallback local UI update if offline
      setOrders(prev => prev.map(o => o.id === orderId ? { ...o, status: nextStatus } : o));
    }
  };

  // Add Category Action
  const handleAddCategory = async (name: string) => {
    if (!user) return;
    try {
      const ref = collection(db, 'restaurants', user.uid, 'menu_categories');
      await addDoc(ref, {
        name,
        display_order: categories.length + 1,
        is_active: true,
      });
    } catch (err) {
      console.error("Error adding category:", err);
      setCategories(prev => [...prev, { id: 'temp-' + Date.now(), restaurant_id: user.uid, name, display_order: prev.length + 1, is_active: true }]);
    }
  };

  // Add Menu Item Action
  const handleAddItem = async (itemData: Omit<MenuItem, 'id' | 'restaurant_id'>) => {
    if (!user) return;
    try {
      const ref = collection(db, 'restaurants', user.uid, 'menu_items');
      await addDoc(ref, {
        ...itemData,
        created_at: new Date().toISOString(),
      });
    } catch (err) {
      console.error("Error adding item:", err);
      setItems(prev => [...prev, { id: 'temp-' + Date.now(), restaurant_id: user.uid, ...itemData }]);
    }
  };

  // Toggle Item Availability
  const handleToggleItemAvailability = async (itemId: string, available: boolean) => {
    if (!user) return;
    try {
      const itemRef = doc(db, 'restaurants', user.uid, 'menu_items', itemId);
      await updateDoc(itemRef, { is_available: available });
    } catch (err) {
      setItems(prev => prev.map(i => i.id === itemId ? { ...i, is_available: available } : i));
    }
  };

  // Delete Item Action
  const handleDeleteItem = async (itemId: string) => {
    if (!user) return;
    try {
      const itemRef = doc(db, 'restaurants', user.uid, 'menu_items', itemId);
      await deleteDoc(itemRef);
    } catch (err) {
      setItems(prev => prev.filter(i => i.id !== itemId));
    }
  };

  // Save Settings Action
  const handleSaveConfig = async (updated: Partial<RestaurantConfig>) => {
    if (!user) return;
    try {
      const configRef = doc(db, 'restaurants', user.uid);
      await setDoc(configRef, updated, { merge: true });
    } catch (err) {
      console.error("Error saving config:", err);
    }
  };

  // Resolve Escalated Chat
  const handleTakeOverChat = async (phone: string) => {
    if (!user) return;
    try {
      const convRef = doc(db, 'restaurants', user.uid, 'conversations', phone);
      await updateDoc(convRef, { status: 'active' });
    } catch (err) {
      setConversations(prev => prev.map(c => c.customer_phone === phone ? { ...c, status: 'active' } : c));
    }
  };

  if (authLoading) {
    return (
      <div className="min-h-screen bg-[#090d16] flex items-center justify-center text-orange-400">
        <div className="flex flex-col items-center space-y-3">
          <div className="w-10 h-10 border-4 border-orange-500/30 border-t-orange-500 rounded-full animate-spin" />
          <span className="text-xs font-semibold tracking-wider uppercase text-slate-400">Loading AIFBAR SaaS...</span>
        </div>
      </div>
    );
  }

  if (!user) {
    return <Login />;
  }

  const escalatedCount = conversations.filter(c => c.status === 'escalated').length;

  return (
    <div className="min-h-screen bg-[#090d16] text-slate-100 flex flex-col font-sans">
      <Navbar
        user={user}
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        escalatedCount={escalatedCount}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'dashboard' && (
          <Dashboard
            orders={orders}
            conversations={conversations}
            onNavigate={setActiveTab}
          />
        )}

        {activeTab === 'orders' && (
          <OrdersPage
            orders={orders}
            onUpdateStatus={handleUpdateOrderStatus}
          />
        )}

        {activeTab === 'menu' && (
          <MenuPage
            categories={categories}
            items={items}
            onAddCategory={handleAddCategory}
            onAddItem={handleAddItem}
            onToggleItemAvailability={handleToggleItemAvailability}
            onDeleteItem={handleDeleteItem}
          />
        )}

        {activeTab === 'conversations' && (
          <ConversationsPage
            conversations={conversations}
            onTakeOverChat={handleTakeOverChat}
          />
        )}

        {activeTab === 'settings' && (
          <SettingsPage
            config={config}
            onSaveConfig={handleSaveConfig}
          />
        )}
      </main>
    </div>
  );
}

export default App;
