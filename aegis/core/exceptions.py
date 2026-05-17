"""Custom exceptions for explicit, typed failure modes."""


class AegisError(Exception):
    """Base exception for AegisRecon."""


class ScopeViolationError(AegisError):
    """Raised when a target falls outside the authorized scope."""


class ConfigurationError(AegisError):
    """Raised when configuration is invalid."""


class NetworkError(AegisError):
    """Raised for retry-exhausted network failures."""


class PluginError(AegisError):
    """Raised for plugin loading or execution failures."""
