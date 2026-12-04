"""
Laneful Python Client Library

A Python client library for the Laneful API with both sync and async support.

Installation:
- Default (sync only): pip install laneful
- Async support: pip install laneful[async]
- Full support: pip install laneful[all]
"""

from typing import List, Optional, Type

from ._version import __version__
from .base import DEFAULT_ORG_BASE_URL
from .exceptions import LanefulAPIError, LanefulAuthError, LanefulError
from .models import (
    Address,
    Attachment,
    Email,
    EmailResponse,
    MailSettings,
    TrackingSettings,
)
from .org_models import (
    ApiKey,
    ApiKeyRequest,
    Bounce,
    CreateDomainRequest,
    CreateTrackRequest,
    CreateWebhookResponse,
    DnsRecord,
    Domain,
    DomainFleetEntry,
    DomainFleetReason,
    DomainSpamRatioRadar,
    EmailStats,
    EmailStatsCounts,
    EmailUsage,
    EmailUsageEntry,
    GooglePostmasterComplianceReport,
    GooglePostmasterDomainStats,
    GooglePostmasterParams,
    GooglePostmasterSpamReport,
    Lane,
    ListBouncesParams,
    ListBouncesResponse,
    ListDomainFleetRadarParams,
    ListDomainFleetRadarResponse,
    ListDomainSpamRatioRadarParams,
    ListDomainSpamRatioRadarResponse,
    ListDomainsParams,
    ListDomainsResponse,
    ListGooglePostmasterComplianceReportsResponse,
    ListGooglePostmasterDomainStatsResponse,
    ListGooglePostmasterSpamReportsParams,
    ListGooglePostmasterSpamReportsResponse,
    ListLanesParams,
    ListLanesResponse,
    ListSndsReportsParams,
    ListSndsReportsResponse,
    ListTracksResponse,
    ListUnsubscribeGroupsParams,
    ListUnsubscribeGroupsResponse,
    ListUnsubscribesParams,
    ListUnsubscribesResponse,
    ListWorkspacesParams,
    ListWorkspacesResponse,
    QueueDepth,
    RelayLane,
    SndsReport,
    SuccessResponse,
    TimeSeriesParams,
    Track,
    TrackQueueDepth,
    Unsubscribe,
    UnsubscribeGroup,
    UpdateDomainRequest,
    UpdateTrackRequest,
    WebhookConfig,
    WebhookConfigRequest,
    Workspace,
)
from .webhooks import (
    DropReason,
    WebhookEvent,
    WebhookEventType,
    WebhookHandler,
    WebhookVerifier,
)

# Always available (sync client)
LanefulClient: Optional[Type] = None
LanefulOrgClient: Optional[Type] = None
try:
    from .client import LanefulClient, LanefulOrgClient  # noqa

    _has_sync = True
except ImportError:
    _has_sync = False

# Conditionally available (async client)
AsyncLanefulClient: Optional[Type] = None
AsyncLanefulOrgClient: Optional[Type] = None
try:
    from .async_client import AsyncLanefulClient, AsyncLanefulOrgClient  # noqa

    _has_async = True
except ImportError:
    _has_async = False

# Build __all__ dynamically based on available imports
__all__ = [
    "__version__",
    "DEFAULT_ORG_BASE_URL",
    # Models (always available)
    "Address",
    "Attachment",
    "Email",
    "EmailResponse",
    "MailSettings",
    "TrackingSettings",
    "CreateDomainRequest",
    "Domain",
    "DomainSpamRatioRadar",
    "GooglePostmasterSpamReport",
    "ListDomainSpamRatioRadarParams",
    "ListDomainSpamRatioRadarResponse",
    "ListDomainsParams",
    "ListDomainsResponse",
    "ListGooglePostmasterSpamReportsParams",
    "ListGooglePostmasterSpamReportsResponse",
    "ListSndsReportsParams",
    "ListSndsReportsResponse",
    "ListUnsubscribeGroupsParams",
    "ListUnsubscribeGroupsResponse",
    "SndsReport",
    "SuccessResponse",
    "UnsubscribeGroup",
    "UpdateDomainRequest",
    "ApiKey",
    "ApiKeyRequest",
    "Bounce",
    "CreateTrackRequest",
    "CreateWebhookResponse",
    "DnsRecord",
    "DomainFleetEntry",
    "DomainFleetReason",
    "EmailStats",
    "EmailStatsCounts",
    "EmailUsage",
    "EmailUsageEntry",
    "GooglePostmasterComplianceReport",
    "GooglePostmasterDomainStats",
    "GooglePostmasterParams",
    "Lane",
    "ListBouncesParams",
    "ListBouncesResponse",
    "ListDomainFleetRadarParams",
    "ListDomainFleetRadarResponse",
    "ListGooglePostmasterComplianceReportsResponse",
    "ListGooglePostmasterDomainStatsResponse",
    "ListLanesParams",
    "ListLanesResponse",
    "ListTracksResponse",
    "ListUnsubscribesParams",
    "ListUnsubscribesResponse",
    "ListWorkspacesParams",
    "ListWorkspacesResponse",
    "QueueDepth",
    "RelayLane",
    "TimeSeriesParams",
    "Track",
    "TrackQueueDepth",
    "Unsubscribe",
    "UpdateTrackRequest",
    "WebhookConfig",
    "WebhookConfigRequest",
    "Workspace",
    "DropReason",
    "WebhookEvent",
    "WebhookEventType",
    "WebhookHandler",
    "WebhookVerifier",
    # Exceptions (always available)
    "LanefulError",
    "LanefulAPIError",
    "LanefulAuthError",
]

# Add clients if available
if _has_sync:
    __all__.extend(["LanefulClient", "LanefulOrgClient"])
if _has_async:
    __all__.extend(["AsyncLanefulClient", "AsyncLanefulOrgClient"])


# Convenience functions to check what's available
def has_sync_support() -> bool:
    """Check if synchronous client support is available."""
    return _has_sync


def has_async_support() -> bool:
    """Check if asynchronous client support is available."""
    return _has_async


def get_available_clients() -> List[str]:
    """Get a list of available client types."""
    clients = []
    if _has_sync:
        clients.append("sync")
    if _has_async:
        clients.append("async")
    return clients


__all__.extend(["has_sync_support", "has_async_support", "get_available_clients"])
