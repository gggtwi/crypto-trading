import yaml
from typing import Optional
from .models import StrategyConfig


class DSLParser:
    """Parse strategy configuration from YAML/JSON."""
    
    def __init__(self):
        self.blocked_words = ["import", "exec", "eval", "open", "__", "os.", "sys.", "subprocess"]
    
    def parse(self, config_str: str) -> StrategyConfig:
        """Parse strategy from YAML string."""
        data = yaml.safe_load(config_str)
        return StrategyConfig(**data)
    
    def parse_file(self, filepath: str) -> StrategyConfig:
        """Parse strategy from file."""
        with open(filepath) as f:
            return self.parse(f.read())
    
    def validate_condition(self, condition: str) -> bool:
        """Validate condition expression for safety."""
        condition_lower = condition.lower()
        for word in self.blocked_words:
            if word in condition_lower:
                return False
        return True
