from abc import ABC, abstractmethod
from groq import Groq
from openai import OpenAI
from langchain_openai import AzureChatOpenAI
from app.config.settings import settings
from typing import List, Dict, Optional


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        stream: bool = False
    ) -> str:
        """Generate completion from LLM"""
        pass


class GroqProvider(BaseLLMProvider):
    """Groq LLM Provider"""
    
    def __init__(self, api_key: str, model: str):
        self.client = Groq(api_key=api_key)
        self.model = model
    
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        stream: bool = False
    ) -> str:
        """Generate completion using Groq API"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            
            if stream:
                return response
            
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"Error calling Groq API: {e}")
            raise


class OpenAIProvider(BaseLLMProvider):
    """OpenAI LLM Provider"""
    
    def __init__(self, api_key: str, model: str):
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        stream: bool = False
    ) -> str:
        """Generate completion using OpenAI API"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            
            if stream:
                return response
            
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            raise


class AzureOpenAIProvider(BaseLLMProvider):
    """Azure OpenAI LLM Provider (EPAM DIAL) using LangChain"""
    
    def __init__(self, api_key: str, endpoint: str, api_version: str, model: str):
        self.client = AzureChatOpenAI(
            api_key=api_key,
            azure_endpoint=endpoint,
            api_version=api_version,
            model=model
        )
        self.model = model
    
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        stream: bool = False
    ) -> str:
        """Generate completion using Azure OpenAI API via LangChain"""
        try:
            # Convert messages to LangChain format
            from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
            
            langchain_messages = []
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                
                if role == "system":
                    langchain_messages.append(SystemMessage(content=content))
                elif role == "assistant":
                    langchain_messages.append(AIMessage(content=content))
                else:
                    langchain_messages.append(HumanMessage(content=content))
            
            # Call the model
            response = await self.client.ainvoke(
                langchain_messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.content
        
        except Exception as e:
            print(f"Error calling Azure OpenAI API: {e}")
            raise


class LLMService:
    """Main LLM Service that delegates to configured provider"""
    
    def __init__(self, provider: str = None):
        """
        Initialize LLM Service with specified provider
        
        Args:
            provider: "groq", "openai", or "azure". If None, uses settings.LLM_PROVIDER
        """
        self.provider_name = provider or settings.LLM_PROVIDER
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self) -> BaseLLMProvider:
        """Initialize the configured LLM provider"""
        if self.provider_name.lower() == "groq":
            if not settings.GROQ_API_KEY:
                raise ValueError("GROQ_API_KEY is required for Groq provider")
            return GroqProvider(
                api_key=settings.GROQ_API_KEY,
                model=settings.GROQ_MODEL
            )
        
        elif self.provider_name.lower() == "openai":
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is required for OpenAI provider")
            return OpenAIProvider(
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL
            )
        
        elif self.provider_name.lower() == "azure":
            if not settings.AZURE_OPENAI_API_KEY:
                raise ValueError("AZURE_OPENAI_API_KEY is required for Azure OpenAI provider")
            return AzureOpenAIProvider(
                api_key=settings.AZURE_OPENAI_API_KEY,
                endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_version=settings.AZURE_OPENAI_API_VERSION,
                model=settings.AZURE_OPENAI_MODEL
            )
        
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider_name}. Supported: groq, openai, azure")
    
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        stream: bool = False
    ) -> str:
        """Generate completion using configured provider"""
        return await self.provider.generate_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream
        )
    
    def get_provider_info(self) -> Dict[str, str]:
        """Get information about current provider"""
        if self.provider_name.lower() == "groq":
            return {
                "provider": "Groq",
                "model": settings.GROQ_MODEL
            }
        elif self.provider_name.lower() == "openai":
            return {
                "provider": "OpenAI",
                "model": settings.OPENAI_MODEL
            }
        elif self.provider_name.lower() == "azure":
            return {
                "provider": "Azure OpenAI (EPAM DIAL)",
                "model": settings.AZURE_OPENAI_MODEL
            }
        return {"provider": "Unknown", "model": "Unknown"}


# Singleton instance - uses provider from settings
llm_service = LLMService()
