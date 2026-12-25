class AutoCommerceError(Exception):
    """Base exception for the application."""

class ConfigError(AutoCommerceError):
    pass

class DataError(AutoCommerceError):
    pass

class VectorStoreError(AutoCommerceError):
    pass

class LLMError(AutoCommerceError):
    pass

class ValidationError(AutoCommerceError):
    pass
