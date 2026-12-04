"""
Asynchronous Laneful API client implementation.

Requires: pip install laneful[async]
"""

import asyncio
import warnings
from typing import Any, Dict, List, Optional, TypeVar

try:
    import aiohttp
except ImportError:
    raise ImportError(
        "AsyncLanefulClient requires aiohttp. Install with: pip install laneful[async]"
    )

from .base import DEFAULT_ORG_BASE_URL, BaseLanefulClient
from .exceptions import LanefulError
from .models import Email, EmailList, EmailResponse, EmailResponseList, MailSettings
from .org_calls import OrgCallsMixin, _Call
from .org_models import (
    ApiKey,
    ApiKeyRequest,
    CreateDomainRequest,
    CreateTrackRequest,
    CreateWebhookResponse,
    Domain,
    EmailStats,
    EmailUsage,
    GooglePostmasterParams,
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
    QueryItems,
    QueueDepth,
    RelayLane,
    SuccessResponse,
    TimeSeriesParams,
    Track,
    UnsubscribeGroup,
    UpdateDomainRequest,
    UpdateTrackRequest,
    WebhookConfig,
    WebhookConfigRequest,
    Workspace,
)

_AT = TypeVar("_AT", bound="_AsyncHttpClient")


class _AsyncHttpClient(BaseLanefulClient):
    """Asynchronous HTTP handling shared by AsyncLanefulClient and AsyncLanefulOrgClient."""

    def __init__(
        self,
        base_url: str,
        auth_token: str,
        timeout: float = 30.0,
        verify_ssl: bool = True,
    ) -> None:
        """
        Initialize the client.

        Args:
            base_url: The base URL for the Laneful API endpoint
            auth_token: Your authentication token
            timeout: Request timeout in seconds (default: 30.0)
            verify_ssl: Whether to verify SSL certificates (default: True)
        """
        super().__init__(base_url, auth_token, timeout, verify_ssl)

        # Create timeout object for aiohttp
        self.aiohttp_timeout = aiohttp.ClientTimeout(total=timeout)

        # Configure SSL context
        self.ssl_context = True if verify_ssl else False

        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create the aiohttp session."""
        if self._session is None or self._session.closed:
            connector = aiohttp.TCPConnector(ssl=self.ssl_context)
            self._session = aiohttp.ClientSession(
                headers=self.headers, timeout=self.aiohttp_timeout, connector=connector
            )
        return self._session

    async def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[QueryItems] = None,
    ) -> Dict[str, Any]:
        """
        Make an async HTTP request to the API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            data: Request data to send as JSON
            params: Query string items (repeated keys supported)

        Returns:
            Response data as dictionary

        Raises:
            LanefulAuthError: If authentication fails
            LanefulAPIError: If the API returns an error
            LanefulError: For other client errors
        """
        url = self._build_url(endpoint)
        session = await self._get_session()

        try:
            async with session.request(
                method=method,
                url=url,
                json=data,
                params=params,
            ) as response:
                # Get response text
                response_text = await response.text()

                # Parse JSON response
                response_data = self._parse_json_response(response_text)

                # Process response and handle errors
                return self._process_response_data(response_data, response.status)

        except asyncio.TimeoutError:
            raise LanefulError("Request timed out")
        except aiohttp.ClientConnectorError:
            raise LanefulError("Failed to connect to Laneful API")
        except aiohttp.ClientError as e:
            raise LanefulError(f"Request failed: {str(e)}")

    async def close(self) -> None:
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def __aenter__(self: _AT) -> _AT:
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.close()
        return None

    def __del__(self) -> None:
        """Cleanup when object is garbage collected."""
        if self._session and not self._session.closed:
            # Don't await in __del__, just warn
            warnings.warn(
                f"{type(self).__name__} session was not closed properly. "
                "Use 'async with client:' or call 'await client.close()' explicitly.",
                ResourceWarning,
                stacklevel=2,
            )


class AsyncLanefulClient(_AsyncHttpClient):
    """
    Asynchronous Laneful client for sending email.

    Create it with your account's sending host (https://your-endpoint.send.laneful.net)
    and a send_only or full_access API key. Workspaces, domains, lanes and the other
    organization resources are on AsyncLanefulOrgClient.

    Example:
        async with AsyncLanefulClient("https://custom-endpoint.send.laneful.net", "your-send-key") as client:
            response = await client.send_email(email)
    """

    async def send_email(
        self, email: Email, mail_settings: Optional[MailSettings] = None
    ) -> EmailResponse:
        """
        Send a single email asynchronously.

        Args:
            email: Email object to send
            mail_settings: Optional request-level mail settings

        Returns:
            EmailResponse with send status and message ID

        Raises:
            LanefulError: If sending fails
        """
        response_data = await self._make_request(
            "POST", "/email/send", self._build_send_payload([email], mail_settings)
        )
        return self._process_email_response(response_data)

    async def send_emails(
        self, emails: EmailList, mail_settings: Optional[MailSettings] = None
    ) -> EmailResponseList:
        """
        Send multiple emails asynchronously.

        Args:
            emails: List of Email objects to send
            mail_settings: Optional request-level mail settings

        Returns:
            List of EmailResponse objects

        Raises:
            LanefulError: If sending fails
        """
        self._validate_emails_list(emails)

        response_data = await self._make_request(
            "POST", "/email/send", self._build_send_payload(emails, mail_settings)
        )

        return self._process_emails_response(response_data, len(emails))

    async def get_email_status(self, message_id: str) -> Dict[str, Any]:
        """
        Get the status of a sent email asynchronously.

        Args:
            message_id: The message ID returned when sending the email

        Returns:
            Dictionary with email status information

        Raises:
            LanefulError: If the request fails
        """
        return await self._make_request("GET", f"/email/{message_id}/status")


class AsyncLanefulOrgClient(OrgCallsMixin, _AsyncHttpClient):
    """
    Asynchronous Laneful organization API client: workspaces, lanes, tracks, domains,
    unsubscribe groups, webhooks, bounces and unsubscribes, API keys, usage and
    deliverability analytics.

    It needs an api_only, read_only or full_access API key. A key scoped to one workspace can
    only call that workspace's endpoints.

    Example:
        async with AsyncLanefulOrgClient("your-org-api-key") as org:
            domains = await org.list_domains(workspace_id)
    """

    def __init__(
        self,
        auth_token: str,
        base_url: str = DEFAULT_ORG_BASE_URL,
        timeout: float = 30.0,
        verify_ssl: bool = True,
    ) -> None:
        """
        Initialize the organization API client.

        Args:
            auth_token: An api_only, read_only or full_access API key
            base_url: Organization API host (default: https://api.laneful.net)
            timeout: Request timeout in seconds (default: 30.0)
            verify_ssl: Whether to verify SSL certificates (default: True)
        """
        super().__init__(base_url, auth_token, timeout, verify_ssl)

    async def list_unsubscribe_groups(
        self, workspace_id: int, params: Optional[ListUnsubscribeGroupsParams] = None
    ) -> ListUnsubscribeGroupsResponse:
        """List unsubscribe groups for a workspace."""
        query = params.to_query() if params else None
        return ListUnsubscribeGroupsResponse.from_dict(
            await self._make_request(
                "GET", f"/workspaces/{workspace_id}/unsubscribe-groups", params=query
            )
        )

    async def create_unsubscribe_group(
        self, workspace_id: int, name: str
    ) -> UnsubscribeGroup:
        """Create an unsubscribe group in a workspace."""
        return self._parse_unsubscribe_group(
            await self._make_request(
                "POST",
                f"/workspaces/{workspace_id}/unsubscribe-groups",
                {"name": name},
            )
        )

    async def update_unsubscribe_group(
        self, workspace_id: int, unsubscribe_group_id: int, name: str
    ) -> UnsubscribeGroup:
        """Update an unsubscribe group."""
        return self._parse_unsubscribe_group(
            await self._make_request(
                "PATCH",
                f"/workspaces/{workspace_id}/unsubscribe-groups/{unsubscribe_group_id}",
                {"name": name},
            )
        )

    async def list_domains(
        self, workspace_id: int, params: Optional[ListDomainsParams] = None
    ) -> ListDomainsResponse:
        """List sending domains for a workspace."""
        query = params.to_query() if params else None
        return ListDomainsResponse.from_dict(
            await self._make_request(
                "GET", f"/workspaces/{workspace_id}/domains", params=query
            )
        )

    async def get_domain(self, workspace_id: int, domain: str) -> Domain:
        """Get a single sending domain by name."""
        encoded = self._encode_path(domain)
        return Domain.from_dict(
            await self._make_request(
                "GET", f"/workspaces/{workspace_id}/domains/{encoded}"
            )
        )

    async def create_domain(
        self, workspace_id: int, request: CreateDomainRequest
    ) -> Domain:
        """Create a sending domain in a workspace."""
        return Domain.from_dict(
            await self._make_request(
                "POST", f"/workspaces/{workspace_id}/domains", request.to_dict()
            )
        )

    async def update_domain(
        self, workspace_id: int, domain: str, request: UpdateDomainRequest
    ) -> Domain:
        """Update a domain's mutable settings (currently the email track)."""
        encoded = self._encode_path(domain)
        return Domain.from_dict(
            await self._make_request(
                "PATCH",
                f"/workspaces/{workspace_id}/domains/{encoded}",
                request.to_dict(),
            )
        )

    async def verify_domain(self, workspace_id: int, domain: str) -> Domain:
        """Trigger DNS verification for a domain."""
        encoded = self._encode_path(domain)
        return Domain.from_dict(
            await self._make_request(
                "POST", f"/workspaces/{workspace_id}/domains/{encoded}/verify"
            )
        )

    async def delete_domain(self, workspace_id: int, domain: str) -> SuccessResponse:
        """Delete a sending domain from a workspace."""
        encoded = self._encode_path(domain)
        return SuccessResponse.from_dict(
            await self._make_request(
                "DELETE", f"/workspaces/{workspace_id}/domains/{encoded}"
            )
        )

    async def list_domain_spam_ratio_radar(
        self, params: Optional[ListDomainSpamRatioRadarParams] = None
    ) -> ListDomainSpamRatioRadarResponse:
        """List domains whose spam complaint ratio reached a critical level."""
        query = params.to_query() if params else None
        return ListDomainSpamRatioRadarResponse.from_dict(
            await self._make_request(
                "GET", "/analytics/radar/domain-spam-ratio", params=query
            )
        )

    async def list_google_postmaster_spam_reports(
        self, params: Optional[ListGooglePostmasterSpamReportsParams] = None
    ) -> ListGooglePostmasterSpamReportsResponse:
        """List daily Google Postmaster Tools spam-rate reports."""
        query = params.to_query() if params else None
        return ListGooglePostmasterSpamReportsResponse.from_dict(
            await self._make_request(
                "GET", "/analytics/google-postmaster/spam-reports", params=query
            )
        )

    async def list_snds_reports(
        self, params: Optional[ListSndsReportsParams] = None
    ) -> ListSndsReportsResponse:
        """List daily Microsoft SNDS reports for the organization's sending IPs."""
        query = params.to_query() if params else None
        return ListSndsReportsResponse.from_dict(
            await self._make_request(
                "GET", "/analytics/microsoft-snds/reports", params=query
            )
        )

    async def _run(self, call: _Call) -> Any:
        """Send an Organization API call and parse its response."""
        return call.parse(
            await self._make_request(
                call.method, call.path, data=call.data, params=call.params
            )
        )

    async def list_workspaces(
        self, params: Optional[ListWorkspacesParams] = None
    ) -> ListWorkspacesResponse:
        """List the organization's workspaces."""
        return await self._run(self._list_workspaces_call(params))  # type: ignore[no-any-return]

    async def create_workspace(self, name: str) -> Workspace:
        """Create a workspace."""
        return await self._run(self._create_workspace_call(name))  # type: ignore[no-any-return]

    async def update_workspace(self, workspace_id: int, name: str) -> SuccessResponse:
        """Rename a workspace."""
        return await self._run(self._update_workspace_call(workspace_id, name))  # type: ignore[no-any-return]

    async def delete_workspace(self, workspace_id: int) -> SuccessResponse:
        """Delete a workspace.

        Its API keys, domains and webhooks are deleted immediately; its remaining data
        (bounces, unsubscribes, groups, templates, logs, settings) 30 days later."""
        return await self._run(self._delete_workspace_call(workspace_id))  # type: ignore[no-any-return]

    async def list_lanes(
        self, params: Optional[ListLanesParams] = None
    ) -> ListLanesResponse:
        """List the organization's lanes."""
        return await self._run(self._list_lanes_call(params))  # type: ignore[no-any-return]

    async def create_ip_lane(self, title: str) -> str:
        """Create an IP lane (its IP is assigned automatically) and return its ID."""
        return await self._run(self._create_ip_lane_call(title))  # type: ignore[no-any-return]

    async def create_relay_lane(self, title: str, relay: RelayLane) -> str:
        """Create an SMTP relay lane (set relay.password) and return its ID."""
        return await self._run(self._create_relay_lane_call(title, relay))  # type: ignore[no-any-return]

    async def get_lane(self, lane_id: str) -> Lane:
        """Get a lane."""
        return await self._run(self._get_lane_call(lane_id))  # type: ignore[no-any-return]

    async def delete_lane(self, lane_id: str) -> SuccessResponse:
        """Delete a lane. Fails with 400 while the lane is in use."""
        return await self._run(self._delete_lane_call(lane_id))  # type: ignore[no-any-return]

    async def list_tracks(
        self, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ListTracksResponse:
        """List the organization's tracks (limit: default 50, max 100)."""
        return await self._run(self._list_tracks_call(cursor, limit))  # type: ignore[no-any-return]

    async def create_track(self, request: CreateTrackRequest) -> Track:
        """Create a track, optionally with lanes."""
        return await self._run(self._create_track_call(request))  # type: ignore[no-any-return]

    async def get_track(self, track_id: str) -> Track:
        """Get a track."""
        return await self._run(self._get_track_call(track_id))  # type: ignore[no-any-return]

    async def update_track(self, track_id: str, request: UpdateTrackRequest) -> Track:
        """Rename a track, add or remove lanes, or replace its tags."""
        return await self._run(self._update_track_call(track_id, request))  # type: ignore[no-any-return]

    async def delete_track(self, track_id: str) -> SuccessResponse:
        """Delete a track. Fails with 400 while the track is in use."""
        return await self._run(self._delete_track_call(track_id))  # type: ignore[no-any-return]

    async def list_track_lanes(
        self, track_id: str, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ListLanesResponse:
        """List a track's lanes."""
        return await self._run(self._list_track_lanes_call(track_id, cursor, limit))  # type: ignore[no-any-return]

    async def get_email_usage(
        self, params: Optional[TimeSeriesParams] = None
    ) -> EmailUsage:
        """How many emails the organization sent, per UTC day or month.

        An email counts as sent when Laneful accepts the send request."""
        return await self._run(self._get_email_usage_call(params))  # type: ignore[no-any-return]

    async def get_email_stats(
        self, params: Optional[TimeSeriesParams] = None
    ) -> EmailStats:
        """Deliveries, bounces, drops, complaints, unsubscribes, opens and clicks, per day or month."""
        return await self._run(self._get_email_stats_call(params))  # type: ignore[no-any-return]

    async def list_webhooks(self, workspace_id: int) -> List[WebhookConfig]:
        """List a workspace's webhooks."""
        return await self._run(self._list_webhooks_call(workspace_id))  # type: ignore[no-any-return]

    async def create_webhook(
        self, workspace_id: int, request: WebhookConfigRequest
    ) -> CreateWebhookResponse:
        """Create a webhook (at most 5 per workspace) and return it with its signing secret."""
        return await self._run(self._create_webhook_call(workspace_id, request))  # type: ignore[no-any-return]

    async def get_webhook(self, workspace_id: int, webhook_id: int) -> WebhookConfig:
        """Get a webhook."""
        return await self._run(self._get_webhook_call(workspace_id, webhook_id))  # type: ignore[no-any-return]

    async def update_webhook(
        self, workspace_id: int, webhook_id: int, request: WebhookConfigRequest
    ) -> WebhookConfig:
        """Replace a webhook's configuration.

        Omitted batch_mode and transformation_type reset to False and "laneful"."""
        return await self._run(  # type: ignore[no-any-return]
            self._update_webhook_call(workspace_id, webhook_id, request)
        )

    async def delete_webhook(
        self, workspace_id: int, webhook_id: int
    ) -> SuccessResponse:
        """Delete a webhook."""
        return await self._run(self._delete_webhook_call(workspace_id, webhook_id))  # type: ignore[no-any-return]

    async def get_webhook_secret(self, workspace_id: int, webhook_id: int) -> str:
        """Read a webhook's signing secret. Read Only organization keys can't call this."""
        return await self._run(self._get_webhook_secret_call(workspace_id, webhook_id))  # type: ignore[no-any-return]

    async def list_bounces(
        self, workspace_id: int, params: Optional[ListBouncesParams] = None
    ) -> ListBouncesResponse:
        """List a workspace's bounces."""
        return await self._run(self._list_bounces_call(workspace_id, params))  # type: ignore[no-any-return]

    async def delete_bounces(
        self, workspace_id: int, emails: List[str]
    ) -> SuccessResponse:
        """Remove addresses from the bounce list, so email is sent to them again."""
        return await self._run(self._delete_bounces_call(workspace_id, emails))  # type: ignore[no-any-return]

    async def list_unsubscribes(
        self, workspace_id: int, params: Optional[ListUnsubscribesParams] = None
    ) -> ListUnsubscribesResponse:
        """List a workspace's unsubscribes."""
        return await self._run(self._list_unsubscribes_call(workspace_id, params))  # type: ignore[no-any-return]

    async def delete_unsubscribes(
        self, workspace_id: int, emails: List[str]
    ) -> SuccessResponse:
        """Remove addresses from a workspace's unsubscribe list."""
        return await self._run(self._delete_unsubscribes_call(workspace_id, emails))  # type: ignore[no-any-return]

    async def list_api_keys(self, workspace_id: int) -> List[ApiKey]:
        """List a workspace's API keys (without their secrets)."""
        return await self._run(self._list_api_keys_call(workspace_id))  # type: ignore[no-any-return]

    async def create_api_key(self, workspace_id: int, request: ApiKeyRequest) -> ApiKey:
        """Create an API key. The returned key is the only time the secret is returned."""
        return await self._run(self._create_api_key_call(workspace_id, request))  # type: ignore[no-any-return]

    async def get_api_key(self, workspace_id: int, api_key_id: str) -> ApiKey:
        """Get an API key (without its secret)."""
        return await self._run(self._get_api_key_call(workspace_id, api_key_id))  # type: ignore[no-any-return]

    async def update_api_key(
        self, workspace_id: int, api_key_id: str, request: ApiKeyRequest
    ) -> ApiKey:
        """Change an API key's name, track or allowed IPs."""
        return await self._run(  # type: ignore[no-any-return]
            self._update_api_key_call(workspace_id, api_key_id, request)
        )

    async def delete_api_key(
        self, workspace_id: int, api_key_id: str
    ) -> SuccessResponse:
        """Delete an API key."""
        return await self._run(self._delete_api_key_call(workspace_id, api_key_id))  # type: ignore[no-any-return]

    async def list_domain_fleet_radar(
        self, params: Optional[ListDomainFleetRadarParams] = None
    ) -> ListDomainFleetRadarResponse:
        """Deliverability health of every sending domain, with the evidence behind it."""
        return await self._run(self._list_domain_fleet_radar_call(params))  # type: ignore[no-any-return]

    async def get_queue_depth(self, track_id: Optional[str] = None) -> QueueDepth:
        """Mail queued for delivery per track and mailbox provider (enterprise only)."""
        return await self._run(self._get_queue_depth_call(track_id))  # type: ignore[no-any-return]

    async def list_google_postmaster_domain_stats(
        self, params: Optional[GooglePostmasterParams] = None
    ) -> ListGooglePostmasterDomainStatsResponse:
        """Daily Google Postmaster Tools stats (spam, rejection, auth and TLS rates)."""
        return await self._run(self._list_google_postmaster_domain_stats_call(params))  # type: ignore[no-any-return]

    async def list_google_postmaster_compliance_reports(
        self, params: Optional[GooglePostmasterParams] = None
    ) -> ListGooglePostmasterComplianceReportsResponse:
        """Google Postmaster verdicts on the Gmail bulk-sender requirements."""
        return await self._run(  # type: ignore[no-any-return]
            self._list_google_postmaster_compliance_reports_call(params)
        )
