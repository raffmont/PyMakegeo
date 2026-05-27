"""Project-specific exceptions."""


class PyMakegeoError(Exception):
    """Base class for PyMakegeo errors."""


class ConfigError(PyMakegeoError):
    """Raised when configuration cannot be parsed or validated."""


class GridError(PyMakegeoError):
    """Raised when grid metadata or gridded data are inconsistent."""


class LegacyIOError(PyMakegeoError):
    """Raised when a legacy file cannot be read or written."""
