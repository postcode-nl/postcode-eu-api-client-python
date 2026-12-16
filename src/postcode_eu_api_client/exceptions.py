"""Exception classes for the Postcode.eu API client."""


class PostcodeEuException(Exception):
    """Base exception for all Postcode.eu API client exceptions."""


class AuthenticationException(PostcodeEuException):
    """Authentication failed with the API."""


class BadRequestException(PostcodeEuException):
    """Bad request sent to the API."""


class CurlException(PostcodeEuException):
    """HTTP request error (equivalent to cURL error in PHP)."""


class CurlNotLoadedException(PostcodeEuException):
    """HTTP library not available (equivalent to cURL not loaded in PHP)."""


class ForbiddenException(PostcodeEuException):
    """Access forbidden by the API."""


class InvalidJsonResponseException(PostcodeEuException):
    """Invalid JSON response received from the API."""


class InvalidPostcodeException(PostcodeEuException):
    """Invalid postcode format provided."""


class InvalidSessionValueException(PostcodeEuException):
    """Invalid session value provided."""


class NotFoundException(PostcodeEuException):
    """Resource not found."""


class ServerUnavailableException(PostcodeEuException):
    """API server is unavailable."""


class TooManyRequestsException(PostcodeEuException):
    """Too many requests sent to the API."""


class UnexpectedException(PostcodeEuException):
    """Unexpected response from the API."""
