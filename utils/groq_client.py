

import os
from groq import Groq


class GroqClient:
    """Client for interacting with Groq API"""
    
    def __init__(self, api_key=None, model="llama-3.1-70b-versatile"):
        """
        Initialize Groq client
        
        Args:
            api_key: Groq API key (defaults to env variable)
            model: Model to use for completions
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.client = Groq(api_key=self.api_key)
        self.model = model
        self.fallback_model = "llama-3.1-8b-instant"
    
    def chat_completion(self, messages, temperature=0.7, max_tokens=2048, use_fallback=False):
        """
        Get chat completion from Groq
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate
            use_fallback: Use faster/smaller model
            
        Returns:
            Response text from the model
        """
        try:
            model = self.fallback_model if use_fallback else self.model
            
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=1,
                stream=False
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            if not use_fallback:
                # Try fallback model if primary fails
                return self.chat_completion(messages, temperature, max_tokens, use_fallback=True)
            else:
                raise Exception(f"Groq API error: {str(e)}")
    
    def get_structured_response(self, system_prompt, user_prompt, temperature=0.5, max_tokens=2048):
        """
        Get structured response with system and user prompts
        
        Args:
            system_prompt: System role instructions
            user_prompt: User query/request
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
            
        Returns:
            Model response text
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return self.chat_completion(messages, temperature, max_tokens)
