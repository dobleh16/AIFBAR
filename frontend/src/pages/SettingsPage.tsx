import React, { useState } from 'react';
import type { RestaurantConfig } from '../types';
import { Settings, Save, Smartphone, DollarSign, ShieldCheck, CheckCircle2 } from 'lucide-react';

interface Props {
  config: RestaurantConfig | null;
  onSaveConfig: (updated: Partial<RestaurantConfig>) => void;
}

export const SettingsPage: React.FC<Props> = ({ config, onSaveConfig }) => {
  const [name, setName] = useState(config?.name || 'AIFBAR Restaurant');
  const [phoneId, setPhoneId] = useState(config?.whatsapp_phone_id || '1029384756');
  const [currency, setCurrency] = useState(config?.currency || 'USD');
  const [minOrder, setMinOrder] = useState(config ? (config.min_order_amount / 100).toString() : '15.00');
  const [fallbackMsg, setFallbackMsg] = useState(
    config?.fallback_message || 'Sorry, I am currently experiencing technical difficulties. Please try again shortly.'
  );
  const [savedSuccess, setSavedSuccess] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSaveConfig({
      name,
      whatsapp_phone_id: phoneId,
      currency,
      min_order_amount: Math.round(parseFloat(minOrder) * 100),
      fallback_message: fallbackMsg,
    });
    setSavedSuccess(true);
    setTimeout(() => setSavedSuccess(false), 3000);
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <Settings className="w-6 h-6 text-orange-400" />
          <span>Restaurant Settings & Integration</span>
        </h1>
        <p className="text-slate-400 text-xs mt-1">
          Configure Meta WhatsApp Cloud API credentials, business hours, and fallback messages
        </p>
      </div>

      {savedSuccess && (
        <div className="bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 p-4 rounded-xl flex items-center space-x-2 text-sm font-semibold">
          <CheckCircle2 className="w-5 h-5" />
          <span>Settings saved successfully!</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-6">
        {/* Restaurant Basic Details */}
        <div className="space-y-4">
          <h3 className="text-base font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-2">
            <ShieldCheck className="w-4 h-4 text-orange-400" />
            <span>General Restaurant Information</span>
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-semibold text-slate-400 block mb-1">Restaurant Name</label>
              <input
                type="text"
                required
                value={name}
                onChange={e => setName(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-orange-500"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-400 block mb-1">Currency Code</label>
              <select
                value={currency}
                onChange={e => setCurrency(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-orange-500"
              >
                <option value="USD">USD ($)</option>
                <option value="COP">COP ($)</option>
                <option value="MXN">MXN ($)</option>
                <option value="EUR">EUR (€)</option>
              </select>
            </div>
          </div>
        </div>

        {/* WhatsApp Meta Integration */}
        <div className="space-y-4 pt-2">
          <h3 className="text-base font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-2">
            <Smartphone className="w-4 h-4 text-orange-400" />
            <span>WhatsApp Business Cloud API Connection</span>
          </h3>

          <div>
            <label className="text-xs font-semibold text-slate-400 block mb-1">WhatsApp Phone Number ID (Meta Graph API)</label>
            <input
              type="text"
              required
              value={phoneId}
              onChange={e => setPhoneId(e.target.value)}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3.5 py-2.5 text-sm text-white font-mono focus:outline-none focus:border-orange-500"
            />
            <p className="text-[11px] text-slate-500 mt-1">
              Found in your Meta Business Suite Developer Portal under WhatsApp Cloud API settings.
            </p>
          </div>
        </div>

        {/* Ordering Rules */}
        <div className="space-y-4 pt-2">
          <h3 className="text-base font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-2">
            <DollarSign className="w-4 h-4 text-orange-400" />
            <span>Business Rules & Limits</span>
          </h3>

          <div>
            <label className="text-xs font-semibold text-slate-400 block mb-1">Minimum Order Amount ($)</label>
            <input
              type="number"
              step="0.01"
              required
              value={minOrder}
              onChange={e => setMinOrder(e.target.value)}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3.5 py-2.5 text-sm text-white font-mono focus:outline-none focus:border-orange-500"
            />
            <p className="text-[11px] text-slate-500 mt-1">
              Orders below this subtotal will trigger an agent reminder during total calculation.
            </p>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-400 block mb-1">Fallback Message (AI Timeout / Error)</label>
            <textarea
              rows={3}
              value={fallbackMsg}
              onChange={e => setFallbackMsg(e.target.value)}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-orange-500"
            />
            <p className="text-[11px] text-slate-500 mt-1">
              Sent automatically to customers if the AI agent encounters an unexpected error or API timeout.
            </p>
          </div>
        </div>

        {/* Submit */}
        <div className="pt-4 border-t border-slate-800 flex justify-end">
          <button
            type="submit"
            className="bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-semibold text-sm px-6 py-2.5 rounded-xl shadow-lg shadow-orange-500/20 transition flex items-center space-x-2"
          >
            <Save className="w-4 h-4" />
            <span>Save Settings</span>
          </button>
        </div>
      </form>
    </div>
  );
};
