"""
Base client functionality shared between sync and async clients.
"""

import json
from abc import ABC
from typing import Any, Dict, Optional
from urllib.parse import quote, urljoin

from ._version import __version__
from .exceptions import LanefulAPIError, LanefulAuthError
from .models import EmailList, EmailResponse, EmailResponseList, MailSettings
from .org_models import (
    UnsubscribeGroup,
)

# Host of the organization API.
DEFAULT_ORG_BASE_URL = "https://api.laneful.net"


class BaseLanefulClient(ABC):
    """
    Base class for Laneful API clients.

    Common functionality for the sending and organization API clients, sync and async.
    """

    def __init__(
        self,
        base_url: str,
        auth_token: str,
        timeout: float = 30.0,
        verify_ssl: bool = True,
    ) -> None:
        """
        Initialize the base client.

        Args:
            base_url: The base URL for the Laneful API endpoint
            auth_token: Your authentication token
            timeout: Request timeout in seconds (default: 30.0)
            verify_ssl: Whether to verify SSL certificates (default: True)
        """
        if not (base_url or "").strip():
            raise ValueError("Base URL cannot be empty")
        if not (auth_token or "").strip():
            raise ValueError("Auth token cannot be empty")

        self.base_url = base_url.strip().rstrip("/")
        self.auth_token = auth_token.strip()
        self.timeout = timeout
        self.verify_ssl = verify_ssl

        self.headers = {
            "Authorization": f"Bearer {self.auth_token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": f"laneful-python/{__version__}",
        }

    def _build_url(self, endpoint: str) -> str:
        """Build the full URL for an API endpoint."""
        return urljoin(self.base_url + "/v1/", endpoint.lstrip("/"))

    def _encode_path(self, value: str) -> str:
        """URL-encode a path segment (matches rawurlencode)."""
        return quote(value, safe="-._~")

    def _build_send_payload(
        self, emails: EmailList, mail_settings: Optional[MailSettings] = None
    ) -> Dict[str, Any]:
        """Build the JSON body for /email/send."""
        payload: Dict[str, Any] = {"emails": [email.to_dict() for email in emails]}
        if mail_settings is not None:
            payload["mail_settings"] = mail_settings.to_dict()
        return payload

    def _process_response_data(
        self, response_data: Dict[str, Any], status_code: int
    ) -> Dict[str, Any]:
        """
        Process response data and handle errors.

        Args:
            response_data: The parsed response data
            status_code: HTTP status code

        Returns:
            Processed response data

        Raises:
            LanefulAuthError: If authentication fails
            LanefulAPIError: If the API returns an error
        """
        # Handle authentication errors
        if status_code == 401:
            raise LanefulAuthError("Invalid authentication token")

        # Handle API errors
        if status_code >= 400:
            # Most errors are {"error": "..."}; request-validation errors and unknown
            # routes on the organization API are {"message": "..."}; a failed lane
            # creation has both, an error code and a message.
            error = response_data.get("error")
            message = response_data.get("message")
            error = error if isinstance(error, str) and error else None
            message = message if isinstance(message, str) and message else None
            if error and message and error != message:
                error_message = f"{error}: {message}"
            else:
                error_message = error or message or f"HTTP {status_code}"
            raise LanefulAPIError(
                message=str(error_message),
                status_code=status_code,
                response_data=response_data,
            )

        return response_data

    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON response text, handling decode errors."""
        try:
            result = json.loads(response_text)
            # Ensure we return a dict, even if the JSON is valid but not a dict
            if isinstance(result, dict):
                return result
            return {"data": result}
        except json.JSONDecodeError:
            return {"message": response_text}

    def _process_email_response(self, response_data: Dict[str, Any]) -> EmailResponse:
        """Process a single email response."""
        return EmailResponse.from_dict(response_data)

    def _process_emails_response(
        self, response_data: Dict[str, Any], email_count: int
    ) -> EmailResponseList:
        """Process bulk email response."""
        # Handle both single response and list of responses
        # Check if the API returned a list wrapped in "data" field
        if "data" in response_data and isinstance(response_data["data"], list):
            return [EmailResponse.from_dict(item) for item in response_data["data"]]
        elif "responses" in response_data:
            return [
                EmailResponse.from_dict(item) for item in response_data["responses"]
            ]
        else:
            # Fallback: create responses for each email
            return [EmailResponse.from_dict(response_data) for _ in range(email_count)]

    def _validate_emails_list(self, emails: EmailList) -> None:
        """Validate that emails list is not empty."""
        if not emails:
            raise ValueError("Email list cannot be empty")

    def _parse_unsubscribe_group(self, data: Dict[str, Any]) -> UnsubscribeGroup:
        """Parse a create/update unsubscribe-group response."""
        payload = data.get("unsubscribe_group")
        if isinstance(payload, dict):
            return UnsubscribeGroup.from_dict(payload)
        return UnsubscribeGroup.from_dict(data)
