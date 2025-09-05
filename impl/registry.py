# registry.py
from typing import Type, Dict
from impl.core import BaseApiHandler, HttpClient


_handler_registry: Dict[str, Type[BaseApiHandler]] = {}

def register(name: str):
    """装饰器：注册 Handler """
    def decorator(cls: Type[BaseApiHandler]):
        _handler_registry[name] = cls
        return cls
    return decorator

def get_handler(name: str, http: HttpClient) -> BaseApiHandler:
    cls = _handler_registry.get(name)
    if not cls:
        raise KeyError(f"No handler registered for '{name}'")
    return cls(http)
