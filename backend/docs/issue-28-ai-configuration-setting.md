# AI Configuration: "Bring Your Own Key" (BYOK) Feature Guide #83

## fixed #83

## 📝 Overview

The **AI Configuration** feature allows users to enhance their experience by providing their own AI API keys (via **OpenRouter**). This "Bring Your Own Key" (BYOK) model provides a dual benefit:

1. **Quota Bypass**: Users can generate unlimited tutorials without being restricted by the platform's monthly credit limits.
2. **Model Flexibility**: Users gain access to a wide variety of state-of-the-art models available on OpenRouter (Claude, Llama, Gemini, etc.), beyond the platform's default selection.

---

## 🏗️ Architecture & Implementation

The feature is implemented across the entire stack, prioritizing security, performance, and user experience.

### 1. Data Security & Encryption

User API keys are never stored in plain text. We use a dedicated `EncryptionService` to ensure that custom keys remain secure:

- **AES-256 Encryption**: Keys are encrypted before being stored in the PostgreSQL database.
- **Dedicated Key Management**: The system uses a standalone `ENCRYPTION_KEY` (configurable via `.env`) to derive the encryption key, decoupling it from the session `SECRET_KEY`. This allows for safer rotation of session secrets without invalidating encrypted user data.
- **Masked Retrieval**: When fetching settings, the platform only returns a masked version of the key (e.g., `sk-or-••••••••`), ensuring sensitive data is never exposed in the browser.

### 2. Backend Logic (`AIService`)

The `AIService.py` acts as the intelligent bridge between our application and AI providers:

- **Provider Switching**: Automatically toggles between official OpenAI endpoints and OpenRouter based on the user's active selection.
- **Strict Performance**: Implements a strict **15-second validation timeout** with **zero retries** to ensure the UI remains snappy even if an external provider is experiencing latency.
- **Fail-Safe Validation**: Validates custom keys immediately upon saving (checking a lightweight `/models` endpoint) to prevent background job failures later.

### 3. API Endpoints

- `GET /api/user/ai-settings`: Retrieves the current configuration, provider state, and masked key.
- `PUT /api/user/ai-settings`: Updates configuration. It intelligently handles masked keys—if the client sends the masked placeholder, the backend preserves the existing encrypted key in the database.
- `GET /api/ai/models`: Dynamically fetches available models from either the platform's system list or the OpenRouter provider list.

---

## 🎨 User Interface (Frontend)

The **Settings** page features a dedicated **AI Configuration** tab designed with a premium, technical aesthetic:

### Premium Segmented Control

Instead of standard dropdowns, we use a sleek **Segmented Toggle** to switch between **System (Default)** and **OpenRouter**. This provides:

- **Visual Weight**: Clearly distinguishes the "Unlimited" path.
- **Instant Switching**: High-performance feel with subtle scale and shadow transitions.

### Smart Model Selection

To reduce friction, the system implements **Smart Auto-Selection**:

- Switching to **System (Default)** automatically selects `gpt-4o-mini`.
- Switching to **OpenRouter** automatically selects the cost-effective `openai/gpt-4o-mini` (or the first available model if unavailable).

---

## 🔄 User Workflow

1. **Select Provider**: Toggle from "System" to "OpenRouter".
2. **Enter Key**: Paste an OpenRouter API key. The platform provides a direct link to the OpenRouter dashboard for convenience.
3. **Save Configuration**: The system validates the key in real-time. On success, the user is instantly granted **UNLIMITED** status.
4. **Bypass Quotas**: During video processing, the backend detects the `use_custom_key` flag and bypasses credit deductions, effectively granting the user a "Pro/Unlimited" experience.

---

## 🔧 Technical Summary (BYOK Logic)

| Component | Responsibility |
| :--- | :--- |
| **Frontend** | State management, model fetching, premium toggle UI, and secure masked-key handling. |
| **Backend API** | Secure encryption/decryption, conditional validation logic, and plan status synchronization. |
| **AI Service** | Strict timeout enforcement, dynamic base URL routing, and provider-specific model formatting. |
| **Database** | Encrypted storage of credentials and persistent `use_custom_key` state tracking. |

## ✅ Final Implementation Details

### Model Strategy (Hybrid Approach)

The system now supports a hybrid model selection strategy to balance ease of use with power:

1. **System Models (Default)**:
    - **GPT-4o Mini**: Cost-effective default for standard users.
    - **GPT-5.1 / GPT-5.2**: High-performance system models for premium usage.

2. **OpenRouter Models (BYOK)**:
    When a user provides their own OpenRouter key, they gain access to a curated list of top-tier models:
    - **Anthropic**: Claude 3.5 Sonnet
    - **Google**: Gemini 3.0 Pro, Gemini 3.0 Flash
    - **OpenAI**: GPT-4o, GPT-4o Mini

### Refactoring & Code Quality

- **`UserService`**: Centralized the `is_user_unlimited` logic into a reusable service to ensure consistent quota bypass checks across `auth`, `user`, and `video` endpoints.
- **Database Hygiene**: Migration scripts were refined to ensure a clean separation between "fictional" development models and actual production-ready OpenRouter models.
