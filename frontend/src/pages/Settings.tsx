import { useState, useEffect, useCallback } from 'react';
import { User, Shield, RefreshCw, Bot, Bell, Check, AlertTriangle, Settings as SettingsIcon } from 'lucide-react';
import Button from '../components/Button';
import Input from '../components/Input';
import Select, { type SelectOption } from '../components/Select';
import { useAuth } from '../hooks/useAuth';
import { aiSettingsApi, type AISettingsUpdate, type AIModel } from '../services/aiSettingsApi';

const PROVIDER_OPTIONS = [
    { label: 'System (Default)', value: 'openai', url: '' },
    { label: 'OpenRouter', value: 'openrouter', url: 'https://openrouter.ai/api/v1' },
];


const WHISPER_MODEL_OPTIONS: SelectOption[] = [
    { label: 'System Default (tiny)', value: '' },
    { label: 'Tiny (Fastest)', value: 'tiny' },
    { label: 'Base', value: 'base' },
    { label: 'Small', value: 'small' },
    { label: 'Medium', value: 'medium' },
    { label: 'Large (Most Accurate)', value: 'large' },
];

// Ensure component is exported as default
const Settings = () => {
    const { user, refetchUser, isAuthenticated, loading } = useAuth();
    // Keep 'auth' for compatibility with existing types/user preference
    const [activeTab, setActiveTab] = useState<'profile' | 'settings' | 'auth' | 'ai'>('profile');
    const [isSaving, setIsSaving] = useState(false);
    const [aiSettingsLoading, setAiSettingsLoading] = useState(false);
    const [aiFormData, setAiFormData] = useState<AISettingsUpdate & { using_system_defaults?: boolean }>({
        openai_api_key: '',
        openai_base_url: '',
        gpt_model: '',
        whisper_model: ''
    });
    const [provider, setProvider] = useState('openai');
    const [availableModels, setAvailableModels] = useState<SelectOption[]>([]);

    const [formData, setFormData] = useState({
        username: user?.username || '',
        fullName: user?.full_name || ''
    });

    // Update form data when user data is loaded or changes
    useEffect(() => {
        if (user) {
            setFormData({
                username: user.username || '',
                fullName: user.full_name || ''
            });
        }
    }, [user]);

    const fetchModels = useCallback(async (providerContext: string) => {
        if (!isAuthenticated || loading) return [];
        try {
            const modelsRes = await aiSettingsApi.getModels(providerContext);
            const formattedModels = modelsRes.data.map((m: AIModel) => ({
                label: `${m.name} (${m.provider})`,
                value: m.id,
            }));
            setAvailableModels(formattedModels);
            return formattedModels;
        } catch (error) {
            console.error('Failed to fetch models', error);
            return [];
        }
    }, [isAuthenticated, loading]);

    // Fetch AI settings and models when tab is active
    useEffect(() => {
        if (activeTab === 'ai' && isAuthenticated && !loading) {
            const fetchData = async () => {
                setAiSettingsLoading(true);
                try {
                    const settingsRel = await aiSettingsApi.getSettings();

                    setAiFormData({
                        openai_api_key: settingsRel.data.openai_api_key_masked || '',
                        openai_base_url: settingsRel.data.openai_base_url || '',
                        gpt_model: settingsRel.data.gpt_model || '',
                        whisper_model: settingsRel.data.whisper_model || '',
                        using_system_defaults: !settingsRel.data.has_api_key
                    });

                    // Determine provider based on use_custom_key flag
                    const initialProvider = settingsRel.data.use_custom_key ? 'openrouter' : 'openai';
                    setProvider(initialProvider);

                    // Fetch models (will use the current key state on backend)
                    const models = await fetchModels(initialProvider);

                    // If no model is set and we're on system, default to gpt-4o-mini
                    const currentModel = settingsRel.data.gpt_model || '';
                    if (!currentModel && initialProvider === 'openai') {
                        setAiFormData(prev => ({ ...prev, gpt_model: 'gpt-4o-mini' }));
                    } else if (!currentModel && models.length > 0) {
                        setAiFormData(prev => ({ ...prev, gpt_model: models[0].value }));
                    }
                } catch (error) {
                    console.error('Failed to fetch AI data', error);
                } finally {
                    setAiSettingsLoading(false);
                }
            };
            fetchData();
        }
    }, [activeTab, fetchModels, isAuthenticated, loading]);

    const handleSave = async () => {
        setIsSaving(true);
        try {
            const api = (await import('../utils/api')).default;
            const notification = (await import('../services/notification')).notification;

            await api.put('/user/profile', {
                full_name: formData.fullName
            });

            await refetchUser();
            notification.success('Profile updated successfully');
        } catch (error: unknown) {
            const notification = (await import('../services/notification')).notification;
            const errorMessage = error instanceof Error ? error.message : 'Failed to update profile';
            notification.error(errorMessage);
        } finally {
            setIsSaving(false);
        }
    };

    const handleSaveAiSettings = async () => {
        setIsSaving(true);
        try {
            const notification = (await import('../services/notification')).notification;

            // Determine what API key to send
            let apiKeyToSend: string | undefined = aiFormData.openai_api_key;

            if (aiFormData.openai_api_key?.includes('•')) {
                // If key is masked, don't send it (backend keeps existing encrypted key)
                apiKeyToSend = undefined;
            }

            // Sync use_custom_key with the provider selection
            const use_custom_key = provider === 'openrouter';

            await aiSettingsApi.updateSettings({
                openai_api_key: apiKeyToSend,
                openai_base_url: aiFormData.openai_base_url,
                gpt_model: aiFormData.gpt_model,
                whisper_model: aiFormData.whisper_model,
                use_custom_key: use_custom_key
            });

            // Refresh settings to get masked key back
            const response = await aiSettingsApi.getSettings();
            setAiFormData({
                openai_api_key: response.data.openai_api_key_masked || '',
                openai_base_url: response.data.openai_base_url || '',
                gpt_model: response.data.gpt_model || '',
                whisper_model: response.data.whisper_model || '',
                using_system_defaults: !response.data.use_custom_key
            });

            // Update provider state based on response use_custom_key flag
            const newProvider = response.data.use_custom_key ? 'openrouter' : 'openai';
            setProvider(newProvider);

            // Refresh models as key might have changed
            await fetchModels(newProvider);

            // Refresh user profile to update unlimited status in sidebar/UI
            await refetchUser();

            notification.success('AI settings updated successfully');
        } catch (error: unknown) {
            const notification = (await import('../services/notification')).notification;
            let errorMessage = 'Failed to update AI settings';
            if (error instanceof Error) {
                errorMessage = error.message;
            } else if (typeof error === 'object' && error !== null && 'message' in error) {
                errorMessage = (error as { message: string }).message;
            } else if (typeof error === 'string') {
                errorMessage = error;
            }
            notification.error(errorMessage);
        } finally {
            setIsSaving(false);
        }
    };

    const handleResetAiSettings = async () => {
        if (!confirm('Are you sure you want to reset to system defaults? This will remove your custom API key.')) return;

        setIsSaving(true);
        try {
            const notification = (await import('../services/notification')).notification;
            await aiSettingsApi.deleteSettings();

            setAiFormData({
                openai_api_key: '',
                openai_base_url: '',
                gpt_model: '',
                whisper_model: '',
                using_system_defaults: true
            });
            setProvider('openai');

            // Refresh models (revert to system defaults)
            await fetchModels('openai');

            // Refresh user profile to update unlimited status in sidebar/UI
            await refetchUser();

            notification.success('AI settings reset to defaults');
        } catch {
            const notification = (await import('../services/notification')).notification;
            notification.error('Failed to reset settings');
        } finally {
            setIsSaving(false);
        }
    };

    const tabs = [
        { id: 'profile', label: 'Edit profile', icon: User },
        { id: 'settings', label: 'Settings', icon: SettingsIcon },
        { id: 'ai', label: 'AI Configuration', icon: Bot },
    ] as const;

    return (
        <div className="max-w-6xl mx-auto px-4 py-8 min-h-screen">
            <h1 className="text-3xl font-bold text-[var(--text-primary)] mb-8">Account Settings</h1>

            {/* Tabs Navigation */}
            <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 overflow-x-auto">
                {tabs.map((tab) => {
                    const Icon = tab.icon;
                    const isActive = activeTab === tab.id;
                    return (
                        <button
                            key={tab.id}
                            onClick={() => setActiveTab(tab.id)}
                            className={`
                                flex items-center gap-2 px-6 py-4 text-sm font-medium border-b-2 transition-all whitespace-nowrap
                                ${isActive
                                    ? 'border-[var(--accent-primary)] text-[var(--accent-primary)]'
                                    : 'border-transparent text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200'
                                }
                            `}
                        >
                            <Icon size={18} />
                            {tab.label}
                        </button>
                    );
                })}
            </div>

            <div className="bg-[var(--bg-card)] rounded-3xl p-8 shadow-sm border border-[var(--border-color)] fade-in">
                {aiSettingsLoading ? (
                    <div className="flex items-center justify-center py-20">
                        <RefreshCw className="animate-spin text-[var(--accent-primary)]" size={40} />
                    </div>
                ) : (
                    <>
                        {/* Profile Tab */}
                        {activeTab === 'profile' && (
                            <div className="space-y-8 animate-in slide-in-from-left-4 duration-300">
                                <div className="flex items-start gap-4 sm:gap-8 flex-col sm:flex-row">
                                    <div className="relative group">
                                        <div className="w-24 h-24 sm:w-32 sm:h-32 rounded-3xl bg-gradient-to-br from-[var(--accent-primary)] to-indigo-600 text-white flex items-center justify-center text-4xl font-bold shadow-lg shadow-blue-500/20">
                                            {(user?.username || user?.email)?.charAt(0).toUpperCase() || 'U'}
                                        </div>
                                    </div>
                                    <div className="flex-1 w-full space-y-6">
                                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                            <div className="space-y-3">
                                                <label className="text-sm font-bold text-[var(--text-secondary)]">Profile Name / Username</label>
                                                <Input
                                                    label=""
                                                    icon={User}
                                                    iconClass="text-[var(--accent-primary)]"
                                                    value={formData.username}
                                                    onChange={(val: string) => setFormData((prev) => ({ ...prev, username: val }))}
                                                    placeholder="Your username"
                                                    disabled
                                                    className="bg-[var(--bg-primary)] border-[var(--border-color)] text-[var(--text-secondary)] rounded-xl"
                                                />
                                            </div>
                                            <div className="space-y-3">
                                                <label className="text-sm font-bold text-[var(--text-secondary)]">Full Name</label>
                                                <Input
                                                    label=""
                                                    placeholder="Your display name"
                                                    value={formData.fullName}
                                                    onChange={(val: string) => setFormData((prev) => ({ ...prev, fullName: val }))}
                                                    className="bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700 focus:border-[var(--accent-primary)] focus:ring-[var(--accent-primary)] rounded-xl"
                                                />
                                            </div>
                                            <div className="space-y-3">
                                                <label className="text-sm font-bold text-[var(--text-secondary)]">Email</label>
                                                <Input
                                                    label=""
                                                    defaultValue={user?.email || ''}
                                                    disabled
                                                    className="bg-[var(--bg-primary)] border-[var(--border-color)] text-[var(--text-secondary)] rounded-xl"
                                                />
                                            </div>
                                        </div>

                                        <div className="border-t border-gray-100 dark:border-gray-700 pt-6 flex justify-end">
                                            <Button
                                                onClick={handleSave}
                                                loading={isSaving}
                                                className="bg-gradient-to-r from-[var(--accent-primary)] to-blue-600 hover:to-blue-700 text-white font-bold px-8 py-3 rounded-xl shadow-lg shadow-blue-500/25 transition-all hover:-translate-y-0.5"
                                            >
                                                Save Changes
                                            </Button>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Settings Tab */}
                        {activeTab === 'settings' && (
                            <div className="space-y-8 animate-in slide-in-from-right-4 duration-300 max-w-2xl">
                                <div className="space-y-6">
                                    <h3 className="text-lg font-bold text-[var(--text-primary)] mb-4">Email Notifications</h3>

                                    <div className="flex items-center justify-between p-4 bg-[var(--bg-primary)] rounded-2xl border border-[var(--border-color)]">
                                        <div className="flex items-center gap-3">
                                            <div className="p-3 bg-[var(--accent-primary)]/10 text-[var(--accent-primary)] rounded-xl">
                                                <Bell size={20} />
                                            </div>
                                            <div>
                                                <p className="font-semibold text-[var(--text-primary)]">Marketing Emails</p>
                                                <p className="text-xs text-[var(--text-secondary)]">Receive news about product updates.</p>
                                            </div>
                                        </div>
                                        <label className="relative inline-flex items-center cursor-pointer">
                                            <input type="checkbox" className="sr-only peer" defaultChecked />
                                            <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-[var(--accent-primary)]/20 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-[var(--accent-primary)]"></div>
                                        </label>
                                    </div>

                                    <div className="flex items-center justify-between p-4 bg-[var(--bg-primary)] rounded-2xl border border-[var(--border-color)]">
                                        <div className="flex items-center gap-3">
                                            <div className="p-3 bg-[var(--accent-primary)]/10 text-[var(--accent-primary)] rounded-xl">
                                                <Shield size={20} />
                                            </div>
                                            <div>
                                                <p className="font-semibold text-[var(--text-primary)]">Security Alerts</p>
                                                <p className="text-xs text-[var(--text-secondary)]">Receive alerts about suspicious logins.</p>
                                            </div>
                                        </div>
                                        <label className="relative inline-flex items-center cursor-pointer">
                                            <input type="checkbox" className="sr-only peer" defaultChecked />
                                            <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-[var(--accent-primary)]/20 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-[var(--accent-primary)]"></div>
                                        </label>
                                    </div>
                                </div>

                                <div className="pt-6 border-t border-gray-100 dark:border-gray-700">
                                    <h3 className="text-lg font-bold text-red-600 mb-4">Danger Zone</h3>
                                    <div className="p-4 border border-red-100 bg-red-50 dark:bg-red-900/10 dark:border-red-900/30 rounded-2xl flex items-center justify-between w-full">
                                        <div>
                                            <p className="font-bold text-red-700 dark:text-red-400">Delete Account</p>
                                            <p className="text-xs text-red-500">Permanently remove your account and data.</p>
                                        </div>
                                        <Button variant="danger" className="h-10 text-sm">Delete</Button>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* AI Settings Tab */}
                        {activeTab === 'ai' && (
                            <div className="space-y-8 animate-in slide-in-from-right-4 duration-300 max-w-3xl">

                                {/* Promotional Banner */}
                                <div className="bg-gradient-to-br from-indigo-600 via-blue-600 to-blue-500 rounded-2xl p-6 relative overflow-hidden shadow-lg shadow-blue-500/20">
                                    <div className="absolute top-0 right-0 -mr-8 -mt-8 opacity-20">
                                        <Bot size={160} className="text-white" />
                                    </div>
                                    <div className="relative z-10 text-center sm:text-left">
                                        <h3 className="text-xl font-bold text-white mb-2 flex items-center gap-2 justify-center sm:justify-start">
                                            <div className="bg-white/20 p-1 rounded-full">
                                                <Check className="w-4 h-4 text-white" />
                                            </div>
                                            Unlock Unlimited Tutorials
                                        </h3>
                                        <p className="text-blue-50 text-base max-w-xl mx-auto sm:mx-0 leading-relaxed">
                                            Enter your <b>OpenRouter API Key</b> below to use your own models and pay zero platform fees.
                                        </p>
                                    </div>
                                </div>

                                <div className="space-y-6">
                                    <div className="flex items-center justify-between">
                                        <h3 className="text-lg font-bold text-[var(--text-primary)]">Custom AI Configuration</h3>
                                        {!aiFormData.using_system_defaults && (
                                            <span className="px-3 py-1 rounded-full bg-amber-100 text-amber-800 text-xs font-bold border border-amber-200 flex items-center gap-1">
                                                <AlertTriangle size={12} />
                                                Using Custom Key
                                            </span>
                                        )}
                                    </div>

                                    <div className="grid grid-cols-1 gap-6">
                                        <div className="space-y-3">
                                            <label className="text-sm font-bold text-[var(--text-secondary)]">AI Provider</label>
                                            <div className="bg-[var(--bg-primary)] p-1 rounded-2xl flex border border-[var(--border-color)]">
                                                {PROVIDER_OPTIONS.map((option) => {
                                                    const isActive = provider === option.value;
                                                    return (
                                                        <button
                                                            key={option.value}
                                                            onClick={async () => {
                                                                if (isActive) return;

                                                                const newProvider = option.value;
                                                                setProvider(newProvider);
                                                                let newUrl = aiFormData.openai_base_url;

                                                                if (newProvider === 'openrouter') {
                                                                    newUrl = 'https://openrouter.ai/api/v1';
                                                                } else {
                                                                    newUrl = ''; // Clear for system
                                                                }

                                                                setAiFormData(prev => ({ ...prev, openai_base_url: newUrl }));

                                                                // Fetch models and auto-select default
                                                                const models = await fetchModels(newProvider);
                                                                if (models.length > 0) {
                                                                    // Try to find gpt-4o-mini for openai, or openai/gpt-4o-mini for openrouter
                                                                    const targetModel = newProvider === 'openai' ? 'gpt-4o-mini' : 'openai/gpt-4o-mini';
                                                                    const foundModel = models.find(m => m.value === targetModel) || models[0];

                                                                    setAiFormData(prev => ({
                                                                        ...prev,
                                                                        gpt_model: foundModel.value,
                                                                        openai_base_url: newUrl
                                                                    }));
                                                                }
                                                            }}
                                                            className={`
                                                                flex-1 py-3 px-4 rounded-xl text-sm font-bold transition-all duration-300
                                                                ${isActive
                                                                    ? 'bg-[var(--bg-card)] text-[var(--accent-primary)] shadow-sm border border-[var(--border-color)] scale-[1.02]'
                                                                    : 'text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200'
                                                                }
                                                            `}
                                                        >
                                                            {option.label}
                                                        </button>
                                                    );
                                                })}
                                            </div>
                                        </div>

                                        {/* API Key Input - Only show if OpenRouter is selected */}
                                        {provider === 'openrouter' && (
                                            <div className="space-y-3 animate-in fade-in slide-in-from-top-2 duration-200">
                                                <label className="text-sm font-bold text-[var(--text-secondary)]">
                                                    OpenRouter API Key Only
                                                </label>
                                                <Input
                                                    label=""
                                                    type="password"
                                                    name="openai_api_key_field"
                                                    id="openai_api_key_field"
                                                    autoComplete="one-time-code"
                                                    data-lpignore="true"
                                                    placeholder="sk-or-..."
                                                    value={aiFormData.openai_api_key}
                                                    onChange={(val: string) => setAiFormData((prev) => ({ ...prev, openai_api_key: val }))}
                                                    className="bg-[var(--bg-primary)] border-[var(--border-color)] text-[var(--text-secondary)] rounded-xl font-mono border-[var(--accent-primary)] focus:ring-[var(--accent-primary)]"
                                                />
                                                <p className="text-xs text-gray-500 dark:text-gray-400">
                                                    Get a key at <a href="https://openrouter.ai/keys" target="_blank" rel="noopener noreferrer" className="text-[var(--accent-primary)] hover:underline">openrouter.ai</a>.
                                                </p>
                                            </div>
                                        )}


                                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                            <div className="space-y-3">
                                                <Select
                                                    label="AI Model"
                                                    placeholder="Select a model..."
                                                    value={aiFormData.gpt_model || ''}
                                                    onChange={(value) => setAiFormData((prev) => ({ ...prev, gpt_model: value }))}
                                                    options={availableModels}
                                                    description={provider === 'openrouter' ? "Select any model available on OpenRouter." : "System managed models."}
                                                />
                                            </div>
                                            <div className="space-y-3">
                                                <Select
                                                    label="Whisper Model"
                                                    value={aiFormData.whisper_model || ''}
                                                    onChange={(value) => setAiFormData((prev) => ({ ...prev, whisper_model: value }))}
                                                    options={WHISPER_MODEL_OPTIONS}
                                                />
                                            </div>
                                        </div>
                                    </div>

                                    <div className="border-t border-gray-100 dark:border-gray-700 pt-6 flex justify-between items-center">
                                        <button
                                            onClick={handleResetAiSettings}
                                            disabled={isSaving || aiFormData.using_system_defaults}
                                            className={`
                                                flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-lg transition-colors
                                                ${aiFormData.using_system_defaults
                                                    ? 'text-gray-400 cursor-not-allowed'
                                                    : 'text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20'
                                                }
                                            `}
                                        >
                                            <RefreshCw size={16} />
                                            Reset to Defaults
                                        </button>

                                        <Button
                                            onClick={handleSaveAiSettings}
                                            loading={isSaving}
                                            className="bg-gradient-to-r from-[var(--accent-primary)] to-blue-600 hover:to-blue-700 text-white font-bold px-8 py-3 rounded-xl shadow-lg shadow-blue-500/25 transition-all hover:-translate-y-0.5"
                                        >
                                            Save Configuration
                                        </Button>
                                    </div>
                                </div>
                            </div>
                        )}
                    </>
                )}
            </div>
        </div>
    );
};

export default Settings;