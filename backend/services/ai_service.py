# AI service for tutorial structuring and frame selection

import json
import hashlib
from typing import Dict, List, Any, Optional, TYPE_CHECKING
from openai import OpenAI
import tiktoken

from core.config import settings
from utils.logger import logger
from core.encryption import encryption_service

if TYPE_CHECKING:
    from models.user_ai_settings import UserAISettings


class AIService:
    """Handles AI operations using OpenAI API with token optimization"""

    def __init__(self, user_settings: Optional["UserAISettings"] = None):
        """
        Initialize OpenAI client and cache.

        Args:
            user_settings: Optional user-specific AI settings.
                          If provided, uses user's custom API key, base URL, and models.
                          Otherwise, falls back to system defaults.
        """
        # Resolve configuration (API key, Base URL, Model ID)
        self.api_key, self.base_url, self.gpt_model = self._resolve_configuration(
            user_settings
        )
        self._cache: Dict[str, Any] = {}

        # Initialize OpenAI client
        if self.base_url:
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        else:
            self.client = OpenAI(api_key=self.api_key)

        # Initialize tokenizer with fallback for non-OpenAI models (e.g. Gemini via OpenRouter)
        try:
            self._encoding = tiktoken.encoding_for_model(self.gpt_model)
        except (KeyError, ValueError):
            logger.warning(
                f"Could not find tokenizer for model {self.gpt_model}, falling back to cl100k_base"
            )
            self._encoding = tiktoken.get_encoding("cl100k_base")

    def _resolve_configuration(
        self, user_settings: Optional["UserAISettings"]
    ) -> tuple[str, Optional[str], str]:
        """
        Determine the API configuration based on user settings and system defaults.

        Returns:
            Tuple containing (api_key, base_url, gpt_model)
        """
        # Default to system settings
        api_key = settings.OPENAI_API_KEY
        base_url = None
        gpt_model = settings.GPT_MODEL

        if not user_settings or not user_settings.use_custom_key:
            return api_key, base_url, gpt_model

        # 1. Expand Custom API Key
        if user_settings.openai_api_key_encrypted:
            try:
                decrypted_key = encryption_service.decrypt(
                    user_settings.openai_api_key_encrypted
                )
                if decrypted_key:
                    api_key = decrypted_key
                    # Force OpenRouter for user-provided keys as per requirements
                    base_url = "https://openrouter.ai/api/v1"
                    logger.info("Using user's custom OpenRouter API key")
            except Exception as e:
                logger.error(f"Failed to decrypt user API key: {e}")
                # Re-raise to prevent silent fallback to system key
                # This ensures the job fails if the user explicitly requested a custom key
                raise e

        # 2. Expand Base URL (if overridden)
        if user_settings.openai_base_url:
            base_url = user_settings.openai_base_url
            logger.info(f"Using custom OpenAI base URL: {base_url}")

        # 3. Expand Model Selection
        # Priority: Specific Model ID > Legacy Model Selection > Default for Custom Key
        if user_settings.ai_model_id:
            gpt_model = user_settings.ai_model_id
            logger.info(f"Using selected OpenRouter model: {gpt_model}")
        elif user_settings.gpt_model:
            gpt_model = user_settings.gpt_model
            logger.info(f"Using custom GPT model: {gpt_model}")
        elif user_settings.openai_api_key_encrypted:
            # Default to GPT-4o Mini if custom key provided but no model selected
            gpt_model = "openai/gpt-4o-mini"
            logger.info(f"Using default custom model: {gpt_model}")

        return api_key, base_url, gpt_model

    def _get_model_to_use(self) -> str:
        """Helper to get the correct model ID for the current provider"""
        model_to_use = self.gpt_model

        # If using official OpenAI API (no custom base_url), we must strip 'openai/' prefix
        # IF the model name has it. OpenRouter requires 'openai/', Official API rejects it.
        if not self.base_url and model_to_use.startswith("openai/"):
            clean_model = model_to_use.replace("openai/", "")
            return clean_model

        # For OpenRouter (base_url is set), we pass the full ID (e.g. 'anthropic/claude-3.5-sonnet')
        return model_to_use

    # ... (skipping validation and token counting methods) ...

    def structure_tutorial(self, transcript: str) -> Dict[str, Any]:
        """
        Structure transcript into tutorial format using GPT with caching

        Args:
            transcript: Full video transcript

        Returns:
            Structured tutorial data
        """
        # Check cache first to avoid expensive API call
        # Cache hit = 0 tokens used, 0 cost, instant response
        cache_key = self._get_cache_key("structure", transcript)
        if cache_key in self._cache:
            logger.info("Using cached tutorial structure (0 tokens)")
            return self._cache[cache_key]

        # Optimized prompt - clear and beginner-friendly
        prompt = f"""Convert this video transcript into a clear, easy-to-understand tutorial.

IMPORTANT: Write for beginners. Use simple language, avoid jargon, and explain concepts clearly.

Return JSON with:
- title: Clear, descriptive title
- introduction: Brief overview (2-3 sentences) explaining what the viewer will learn
- steps: Array of steps, each with:
  * step_number: Sequential number
  * title: Clear action-oriented title (e.g., "Open the Settings Menu")
  * explanation: Easy-to-understand explanation that:
    - Uses simple, everyday language
    - Breaks down complex ideas into simple parts
    - Includes specific examples when helpful
    - Explains WHY the step matters
    - Is 3-5 sentences long

Example good explanation:
"First, you need to open the settings menu. This is where all the app's configuration options are stored. To do this, click the gear icon in the top-right corner of the screen. The settings menu will appear as a sidebar on the right side. This gives you access to customize how the app works."

Transcript:
{transcript}"""

        # Count input tokens
        input_tokens = self._count_tokens(prompt)
        logger.info(f"Structuring tutorial - Input tokens: {input_tokens}")

        model_to_use = self._get_model_to_use()
        if model_to_use != self.gpt_model:
            logger.info(f"Stripped 'openai/' prefix for official API: {model_to_use}")

        response = self.client.chat.completions.create(
            model=model_to_use,
            messages=[
                {
                    "role": "system",
                    "content": "You are a tutorial structuring expert. Respond with valid JSON only.",
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=4096,  # Standard limit for full-length tutorials
            temperature=0.7,
            response_format={"type": "json_object"},
        )

        result = json.loads(response.choices[0].message.content)

        # Log token usage
        output_tokens = response.usage.completion_tokens
        total_tokens = response.usage.total_tokens
        logger.info(
            f"Tutorial structured - Output: {output_tokens}, Total: {total_tokens} tokens"
        )
        logger.info(f"Generated {len(result.get('steps', []))} steps")

        # Cache result
        self._cache[cache_key] = result
        return result

    @staticmethod
    def validate_api_key(api_key: str, base_url: Optional[str] = None) -> bool:
        """
        Validate an OpenAI-compatible (e.g. OpenRouter) API key by making a lightweight request to the models list.

        Args:
            api_key: The API key to validate.
            base_url: Optional custom base URL.

        Returns:
            True if key is valid.

        Raises:
            Exception: If validation fails (Authentication, Timeout, etc.)
        """
        if not api_key:
            return False

        try:
            # Create a temporary client for validation with an explicit timeout and NO retries
            client = (
                OpenAI(api_key=api_key, base_url=base_url, timeout=30.0, max_retries=0)
                if base_url
                else OpenAI(api_key=api_key, timeout=30.0, max_retries=0)
            )

            # A lightweight request to list models is enough to verify authentication.
            # This catches 401 Unauthorized errors early.
            client.models.list()
            return True
        except Exception as e:
            logger.warning(f"API key validation failed: {e}")
            raise e

    def _count_tokens(self, text: str) -> int:
        """
        Count tokens in text using tiktoken

        Rationale: Accurate token counting is essential for:
        1. Cost monitoring - OpenAI charges per token
        2. Prompt optimization - Stay within model limits (128k for GPT-4)
        3. Performance tracking - Identify expensive operations

        Using tiktoken (OpenAI's official tokenizer) ensures accuracy
        compared to simple word/character counting which can be off by 2-3x
        """
        return len(self._encoding.encode(text))

    def _get_cache_key(self, prefix: str, data: str) -> str:
        """
        Generate deterministic cache key from input data

        Rationale: In-memory caching reduces API costs by ~30% for:
        - Repeated tutorial generations (same video processed multiple times)
        - Development/testing iterations
        - User retries after errors

        Using MD5 hash because:
        - Fast computation (important for caching overhead)
        - Collision-resistant for our use case (small dataset)
        - Compact key size (32 chars vs potentially long transcripts)
        - Not used for security, so MD5 is acceptable
        """
        return f"{prefix}:{hashlib.md5(data.encode()).hexdigest()}"

    def select_best_frame(
        self, step: Dict[str, Any], candidate_frames: List[Dict]
    ) -> Dict:
        """
        Select best frame for a tutorial step using GPT-4o-mini vision with low-detail mode

        Args:
            step: Tutorial step data
            candidate_frames: List of candidate frame data

        Returns:
            Selected frame data
        """
        if len(candidate_frames) == 1:
            return candidate_frames[0]

        # Check cache
        cache_data = f"{step['step_number']}:{step['title']}:{len(candidate_frames)}"
        cache_key = self._get_cache_key("frame", cache_data)
        if cache_key in self._cache:
            cached_idx = self._cache[cache_key]
            logger.info(
                f"Using cached frame selection for step {step['step_number']} (0 tokens)"
            )
            return candidate_frames[cached_idx]

        # Optimized prompt - minimal text
        prompt_text = f"""Select frame (1-{len(candidate_frames)}) that best shows:
Step {step["step_number"]}: {step["title"]}
{step["explanation"]}

Respond with only the frame number."""

        content = [{"type": "text", "text": prompt_text}]

        # Add images with LOW DETAIL - this is the key optimization!
        #
        # Token cost comparison per image:
        # - "high" detail: 1,105 tokens (512x512 tiles) = $0.01 per image
        # - "low" detail:  85 tokens (fixed) = $0.0008 per image
        #
        # For 3 candidate frames:
        # - High detail: 3,315 tokens = $0.03 per step
        # - Low detail:  255 tokens = $0.0024 per step
        # Savings: 92% reduction in image processing costs!
        #
        # Trade-off: Low detail is sufficient for frame selection because:
        # 1. We only need to identify UI elements/screen state
        # 2. Text readability isn't critical (we have transcript)
        # 3. General composition is preserved at low resolution
        for idx, frame in enumerate(candidate_frames, 1):
            content.append(
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{frame['base64']}",
                        "detail": "low",  # CRITICAL: Reduces to 85 tokens per image
                    },
                }
            )
            content.append({"type": "text", "text": f"Frame {idx}"})

        try:
            # Estimate tokens (85 per image + text)
            estimated_tokens = len(candidate_frames) * 85 + self._count_tokens(
                prompt_text
            )
            logger.info(
                f"Selecting frame for step {step['step_number']} - Estimated: ~{estimated_tokens} tokens ({len(candidate_frames)} frames)"
            )

            # Use sanitized model ID
            model_to_use = self._get_model_to_use()

            response = self.client.chat.completions.create(
                model=model_to_use,
                messages=[{"role": "user", "content": content}],
                max_tokens=10,
                temperature=0.3,
            )

            # Log actual usage with breakdown
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens

            # Calculate image tokens (total - text tokens)
            text_tokens = self._count_tokens(prompt_text)
            image_tokens = prompt_tokens - text_tokens
            avg_tokens_per_image = (
                image_tokens / len(candidate_frames) if len(candidate_frames) > 0 else 0
            )

            logger.info(
                f"Frame selected - Total: {total_tokens} tokens | "
                f"Prompt: {prompt_tokens} (text: {text_tokens}, images: {image_tokens}) | "
                f"Avg per image: {avg_tokens_per_image:.0f} tokens | "
                f"Completion: {completion_tokens}"
            )

            # Extract frame number
            response_text = response.choices[0].message.content.strip()
            frame_num = int("".join(filter(str.isdigit, response_text)))
            frame_num = max(1, min(frame_num, len(candidate_frames)))

            # Cache the selected index (not the frame data itself)
            # Rationale: Store index instead of frame dict to:
            # 1. Minimize memory usage (int vs dict with base64 image)
            # 2. Allow cache to work even if frame list changes slightly
            # 3. Keep cache size manageable for long-running processes
            selected_idx = frame_num - 1
            self._cache[cache_key] = selected_idx

            return candidate_frames[selected_idx]

        except Exception as e:
            logger.warning(f"Error selecting frame with GPT: {e}, using fallback")
            # Return middle frame as fallback
            return candidate_frames[len(candidate_frames) // 2]
