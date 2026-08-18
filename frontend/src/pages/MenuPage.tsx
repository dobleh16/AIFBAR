import React, { useState } from 'react';
import type { MenuCategory, MenuItem } from '../types';
import { UtensilsCrossed, Plus, Trash2, CheckCircle2, XCircle } from 'lucide-react';

interface Props {
  categories: MenuCategory[];
  items: MenuItem[];
  onAddCategory: (name: string) => void;
  onAddItem: (item: Omit<MenuItem, 'id' | 'restaurant_id'>) => void;
  onToggleItemAvailability: (itemId: string, available: boolean) => void;
  onDeleteItem: (itemId: string) => void;
}

export const MenuPage: React.FC<Props> = ({
  categories,
  items,
  onAddCategory,
  onAddItem,
  onToggleItemAvailability,
  onDeleteItem,
}) => {
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [newCatName, setNewCatName] = useState('');
  const [showAddCat, setShowAddCat] = useState(false);

  // New Item Form Modal State
  const [showAddItem, setShowAddItem] = useState(false);
  const [name, setName] = useState('');
  const [desc, setDesc] = useState('');
  const [price, setPrice] = useState('');
  const [categoryId, setCategoryId] = useState('');
  const [ingredients, setIngredients] = useState('');

  const filteredItems = selectedCategory
    ? items.filter(i => i.category_id === selectedCategory)
    : items;

  const handleCreateCategory = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newCatName.trim()) return;
    onAddCategory(newCatName.trim());
    setNewCatName('');
    setShowAddCat(false);
  };

  const handleCreateItem = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !price || !categoryId) return;
    const priceCents = Math.round(parseFloat(price) * 100);
    const ingList = ingredients
      ? ingredients.split(',').map(i => i.trim()).filter(Boolean)
      : [];

    onAddItem({
      category_id: categoryId,
      name,
      description: desc,
      price: priceCents,
      ingredients: ingList,
      available_extras: [],
      is_available: true,
    });

    setName('');
    setDesc('');
    setPrice('');
    setIngredients('');
    setShowAddItem(false);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            <UtensilsCrossed className="w-6 h-6 text-orange-400" />
            <span>Menu & Catalogue Management</span>
          </h1>
          <p className="text-slate-400 text-xs mt-1">
            Configure dishes, categories, pricing, and availability used by the AI Agent
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => setShowAddCat(true)}
            className="bg-slate-800 hover:bg-slate-700 text-white text-xs font-semibold px-3.5 py-2 rounded-xl border border-slate-700 transition flex items-center space-x-1.5"
          >
            <Plus className="w-4 h-4" />
            <span>Add Category</span>
          </button>

          <button
            onClick={() => {
              if (categories.length > 0) setCategoryId(categories[0].id);
              setShowAddItem(true);
            }}
            className="bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white text-xs font-semibold px-4 py-2 rounded-xl shadow-lg shadow-orange-500/20 transition flex items-center space-x-1.5"
          >
            <Plus className="w-4 h-4" />
            <span>Add Dish</span>
          </button>
        </div>
      </div>

      {/* Category Pills Filter */}
      <div className="flex items-center space-x-2 overflow-x-auto pb-2">
        <button
          onClick={() => setSelectedCategory(null)}
          className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition ${
            selectedCategory === null
              ? 'bg-orange-500 text-white shadow-md'
              : 'glass-card text-slate-300 hover:text-white'
          }`}
        >
          All Items ({items.length})
        </button>

        {categories.map(cat => {
          const count = items.filter(i => i.category_id === cat.id).length;
          return (
            <button
              key={cat.id}
              onClick={() => setSelectedCategory(cat.id)}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition ${
                selectedCategory === cat.id
                  ? 'bg-orange-500 text-white shadow-md'
                  : 'glass-card text-slate-300 hover:text-white'
              }`}
            >
              {cat.name} ({count})
            </button>
          );
        })}
      </div>

      {/* Menu Items Table / Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredItems.map(item => {
          const catName = categories.find(c => c.id === item.category_id)?.name || 'General';
          return (
            <div key={item.id} className="glass-card rounded-xl p-4 flex flex-col justify-between space-y-3">
              <div>
                <div className="flex justify-between items-start">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-orange-400 bg-orange-500/10 px-2 py-0.5 rounded-full border border-orange-500/20">
                      {catName}
                    </span>
                    <h3 className="text-base font-bold text-white mt-1">{item.name}</h3>
                  </div>
                  <span className="text-base font-mono font-extrabold text-emerald-400">
                    ${(item.price / 100).toFixed(2)}
                  </span>
                </div>

                <p className="text-xs text-slate-400 mt-2 line-clamp-2">
                  {item.description || 'No description provided.'}
                </p>

                {item.ingredients && item.ingredients.length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1">
                    {item.ingredients.map((ing, idx) => (
                      <span key={idx} className="bg-slate-900 text-slate-300 text-[10px] px-2 py-0.5 rounded-md border border-slate-800">
                        {ing}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {/* Actions Footer */}
              <div className="pt-3 border-t border-slate-800/80 flex items-center justify-between">
                <button
                  onClick={() => onToggleItemAvailability(item.id, !item.is_available)}
                  className={`flex items-center space-x-1 text-xs font-semibold px-2.5 py-1 rounded-lg transition ${
                    item.is_available
                      ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
                      : 'bg-slate-800 text-slate-400 border border-slate-700'
                  }`}
                >
                  {item.is_available ? (
                    <>
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Available</span>
                    </>
                  ) : (
                    <>
                      <XCircle className="w-3.5 h-3.5" />
                      <span>Out of Stock</span>
                    </>
                  )}
                </button>

                <button
                  onClick={() => onDeleteItem(item.id)}
                  className="p-1.5 rounded-lg text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 transition"
                  title="Delete dish"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Add Category Modal */}
      {showAddCat && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <form onSubmit={handleCreateCategory} className="glass-panel p-6 rounded-2xl w-full max-w-sm space-y-4 border border-slate-800">
            <h3 className="text-lg font-bold text-white">Create Category</h3>
            <div>
              <label className="text-xs text-slate-400 block mb-1">Category Name</label>
              <input
                type="text"
                required
                placeholder="e.g. Starters, Main Course, Drinks"
                value={newCatName}
                onChange={e => setNewCatName(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-orange-500"
              />
            </div>
            <div className="flex justify-end space-x-2 pt-2">
              <button
                type="button"
                onClick={() => setShowAddCat(false)}
                className="px-4 py-2 text-xs font-semibold text-slate-400 hover:text-white"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="bg-orange-500 hover:bg-orange-600 text-white text-xs font-semibold px-4 py-2 rounded-xl"
              >
                Save Category
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Add Dish Modal */}
      {showAddItem && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <form onSubmit={handleCreateItem} className="glass-panel p-6 rounded-2xl w-full max-w-md space-y-4 border border-slate-800">
            <h3 className="text-lg font-bold text-white">Add New Dish</h3>

            <div>
              <label className="text-xs text-slate-400 block mb-1">Category</label>
              <select
                value={categoryId}
                onChange={e => setCategoryId(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-orange-500"
              >
                {categories.map(cat => (
                  <option key={cat.id} value={cat.id}>
                    {cat.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-xs text-slate-400 block mb-1">Dish Name</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Bacon Burger"
                  value={name}
                  onChange={e => setName(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-orange-500"
                />
              </div>

              <div>
                <label className="text-xs text-slate-400 block mb-1">Price ($ USD)</label>
                <input
                  type="number"
                  step="0.01"
                  required
                  placeholder="12.50"
                  value={price}
                  onChange={e => setPrice(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-orange-500 font-mono"
                />
              </div>
            </div>

            <div>
              <label className="text-xs text-slate-400 block mb-1">Description</label>
              <textarea
                rows={2}
                placeholder="Crispy bacon, cheddar cheese, special sauce..."
                value={desc}
                onChange={e => setDesc(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-orange-500"
              />
            </div>

            <div>
              <label className="text-xs text-slate-400 block mb-1">Ingredients (comma separated)</label>
              <input
                type="text"
                placeholder="Beef, Bacon, Cheddar, Sauce"
                value={ingredients}
                onChange={e => setIngredients(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-white focus:outline-none focus:border-orange-500"
              />
            </div>

            <div className="flex justify-end space-x-2 pt-2">
              <button
                type="button"
                onClick={() => setShowAddItem(false)}
                className="px-4 py-2 text-xs font-semibold text-slate-400 hover:text-white"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="bg-orange-500 hover:bg-orange-600 text-white text-xs font-semibold px-4 py-2 rounded-xl"
              >
                Create Dish
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
