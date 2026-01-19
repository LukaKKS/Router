"""
LLM Client for Router
Supports OpenAI API (GPT models)
"""

import os
import json
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class OpenAIClient:
    """
    OpenAI API client for structured summary generation
    """
    
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o-mini",
        temperature: float = 0.0,
        max_tokens: int = 500
    ):
        """
        Args:
            api_key: OpenAI API key
            model: Model name (default: gpt-4o-mini)
            temperature: Sampling temperature (0 = deterministic)
            max_tokens: Maximum tokens in response
        """
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError(
                "OpenAI library not installed. "
                "Install it with: pip install openai"
            )
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        logger.info(f"OpenAI client initialized (model={model})")
    
    def generate(self, prompt: str) -> str:
        """
        Generate structured summary using OpenAI API
        
        Args:
            prompt: Input prompt
        
        Returns:
            JSON string with structured summary
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that analyzes questions and provides structured summaries in JSON format. Provide ONLY the JSON output, no additional text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                response_format={"type": "json_object"}  # Force JSON output
            )
            
            # Extract response
            content = response.choices[0].message.content
            
            # Validate JSON
            try:
                json.loads(content)  # Just to validate
            except json.JSONDecodeError:
                logger.warning("Response is not valid JSON, wrapping in default structure")
                content = json.dumps({
                    "task_format": "unknown",
                    "domain_hint": "general",
                    "key_concepts": [],
                    "routing_summary": content
                })
            
            return content
            
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}")
            # Return default structure on error
            return json.dumps({
                "task_format": "unknown",
                "domain_hint": "general",
                "key_concepts": [],
                "routing_summary": "Error generating summary"
            })


class MockLLMClient:
    """
    Mock LLM client for testing (no API calls)
    """
    
    def __init__(self):
        logger.warning("Using MockLLMClient - no real LLM calls will be made")
    
    def generate(self, prompt: str) -> str:
        """
        Return mock structured summary
        
        Args:
            prompt: Input prompt (ignored)
        
        Returns:
            JSON string with mock summary
        """
        return json.dumps({
            "task_format": "multiple choice question",
            "domain_hint": "general knowledge",
            "key_concepts": ["reasoning", "analysis"],
            "routing_summary": "requires analytical reasoning and domain knowledge"
        })


def create_llm_client(config: Dict[str, Any], api_keys: Optional[Dict[str, Any]] = None) -> Any:
    """
    Factory function to create LLM client
    
    Args:
        config: Router configuration
        api_keys: API keys configuration (optional)
    
    Returns:
        LLM client instance (OpenAI or Mock)
    """
    # Try to load API keys
    if api_keys is None:
        try:
            import yaml
            api_keys_path = "config/api_keys.yaml"
            if os.path.exists(api_keys_path):
                with open(api_keys_path, 'r') as f:
                    api_keys = yaml.safe_load(f)
                logger.info("API keys loaded from config/api_keys.yaml")
        except Exception as e:
            logger.warning(f"Could not load API keys: {e}")
            api_keys = None
    
    # Try to create OpenAI client
    if api_keys and 'openai' in api_keys:
        try:
            openai_config = api_keys['openai']
            client = OpenAIClient(
                api_key=openai_config['api_key'],
                model=openai_config.get('model', 'gpt-4o-mini'),
                temperature=openai_config.get('temperature', 0.0),
                max_tokens=openai_config.get('max_tokens', 500)
            )
            logger.info("✅ Using real OpenAI API client")
            return client
        except Exception as e:
            logger.error(f"Failed to create OpenAI client: {e}")
    
    # Fallback to mock client
    logger.warning("⚠️ Using MockLLMClient - install openai and configure API keys for real LLM")
    return MockLLMClient()
