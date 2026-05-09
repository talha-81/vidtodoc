import api from '../utils/api';

export interface AISettingsUpdate {
    openai_api_key?: string;
    openai_base_url?: string;
    gpt_model?: string;
    whisper_model?: string;
    use_custom_key?: boolean;
}

export interface AISettingsResponse {
    openai_api_key_masked?: string;
    openai_base_url?: string;
    gpt_model?: string;
    whisper_model?: string;
    has_api_key: boolean;
    use_custom_key: boolean;
}

export interface AIModel {
    id: string;
    name: string;
    description?: string;
    context_length?: number;
    provider: string;
    is_vision_capable: boolean;
}

export const aiSettingsApi = {
    getSettings: () => api.get<AISettingsResponse>('/user/ai-settings'),
    updateSettings: (data: AISettingsUpdate) => api.put<AISettingsResponse>('/user/ai-settings', data),
    deleteSettings: () => api.delete('/user/ai-settings'),
    getModels: (provider?: string) => api.get<AIModel[]>('/ai/models', { params: { provider } }),
};
