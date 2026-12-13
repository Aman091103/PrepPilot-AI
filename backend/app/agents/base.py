from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, llm_service):
        self.llm_service = llm_service
    
    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent logic"""
        pass
    
    def build_prompt(self, template: str, **kwargs) -> str:
        """Build prompt from template"""
        return template.format(**kwargs)