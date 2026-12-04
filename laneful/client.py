"""
Synchronous Laneful API client implementation.

Requires: pip install laneful (included by default)
"""

from typing import Any, Dict, List, Optional

try:
    import requests
except ImportError:
    raise ImportError(
        "LanefulClient requires requests. "
        "Install with: pip install laneful[sync] or pip install laneful"
    )

from .base import BaseLanefulClient
from .org_calls import _Call
from .org_models import (
    ApiKey,
    ApiKeyRequest,
    CreateTrackRequest,
    CreateWebhookResponse,
    EmailStats,
    EmailUsage,
    GooglePostmasterParams,
    Lane,
    ListBouncesParams,
    ListBouncesResponse,
    ListDomainFleetRadarParams,
    ListDomainFleetRadarResponse,
    ListGooglePostmasterComplianceReportsResponse,
    ListGooglePostmasterDomainStatsResponse,
    ListLanesParams,
    ListLanesResponse,
    ListTracksResponse,
    ListUnsubscribesParams,
    ListUnsubscribesResponse,
    ListWorkspacesParams,
    ListWorkspacesResponse,
    QueueDepth,
    RelayLane,
    TimeSeriesParams,
    Track,
    UpdateTrackRequest,
    WebhookConfig,
    WebhookConfigRequest,
    Workspace,
)
from .exceptions import LanefulError
from .models import Email, EmailList, EmailResponse, EmailResponseList, MailSettings
from .org_models import (
    CreateDomainRequest,
    Domain,
    ListDomainSpamRatioRadarParams,
    ListDomainSpamRatioRadarResponse,
    ListDomainsParams,
    ListDomainsResponse,
    ListGooglePostmasterSpamReportsParams,
    ListGooglePostmasterSpamReportsResponse,
    ListSndsReportsParams,
    ListSndsReportsResponse,
    ListUnsubscribeGroupsParams,
    ListUnsubscribeGroupsResponse,
    QueryItems,
    SuccessResponse,
    UnsubscribeGroup,
    UpdateDomainRequest,
)


class LanefulClient(BaseLanefulClient):
    """
    Laneful API client for sending emails and managing organization resources.

    Email sending uses a send host (https://your-endpoint.send.laneful.net).
    Domain, unsubscribe-group, and analytics endpoints use the organization
    API host (https://api.laneful.net).

    Example:
        client = LanefulClient("https://custom-endpoint.send.laneful.net", "your-auth-token")

        email = Email(
            from_address=Address(email="sender@example.com", name="Your Name"),
            to=[Address(email="recipient@example.com", name="Recipient Name")],
            subject="Hello from Laneful",
            text_content="This is a test email.",
            html_content="<h1>This is a test email.</h1>",
        )

        response = client.send_email(email)
        print(f"Email sent successfully: {response.status}")
    """

    def __init__(
        self,
        base_url: str,
        auth_token: str,
        timeout: float = 30.0,
        verify_ssl: bool = True,
    ) -> None:
        """
        Initialize the synchronous Laneful client.

        Args:
            base_url: The base URL for the Laneful API endpoint
            auth_token: Your authentication token
            timeout: Request timeout in seconds (default: 30.0)
            verify_ssl: Whether to verify SSL certificates (default: True)
        """
        super().__init__(base_url, auth_token, timeout, verify_ssl)

        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[QueryItems] = None,
    ) -> Dict[str, Any]:
        """
        Make an HTTP request to the API.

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

        try:
            response = self.session.request(
                method=method,
                url=url,
                json=data,
                params=params,
                timeout=self.timeout,
                verify=self.verify_ssl,
                headers=self.headers,
            )

            # Parse JSON response
            response_data = self._parse_json_response(response.text)

            # Process response and handle errors
            return self._process_response_data(response_data, response.status_code)

        except requests.exceptions.Timeout:
            raise LanefulError("Request timed out")
        except requests.exceptions.ConnectionError:
            raise LanefulError("Failed to connect to Laneful API")
        except requests.exceptions.RequestException as e:
            raise LanefulError(f"Request failed: {str(e)}")

    def send_email(
        self, email: Email, mail_settings: Optional[MailSettings] = None
    ) -> EmailResponse:
        """
        Send a single email.

        Args:
            email: Email object to send
            mail_settings: Optional request-level mail settings

        Returns:
            EmailResponse with send status and message ID

        Raises:
            LanefulError: If sending fails
        """
        response_data = self._make_request(
            "POST", "/email/send", self._build_send_payload([email], mail_settings)
        )
        return self._process_email_response(response_data)

    def send_emails(
        self, emails: EmailList, mail_settings: Optional[MailSettings] = None
    ) -> EmailResponseList:
        """
        Send multiple emails.

        Args:
            emails: List of Email objects to send
            mail_settings: Optional request-level mail settings

        Returns:
            List of EmailResponse objects

        Raises:
            LanefulError: If sending fails
        """
        self._validate_emails_list(emails)

        response_data = self._make_request(
            "POST", "/email/send", self._build_send_payload(emails, mail_settings)
        )

        return self._process_emails_response(response_data, len(emails))

    def get_email_status(self, message_id: str) -> Dict[str, Any]:
        """
        Get the status of a sent email.

        Args:
            message_id: The message ID returned when sending the email

        Returns:
            Dictionary with email status information

        Raises:
            LanefulError: If the request fails
        """
        return self._make_request("GET", f"/email/{message_id}/status")

    def list_unsubscribe_groups(
        self, workspace_id: int, params: Optional[ListUnsubscribeGroupsParams] = None
    ) -> ListUnsubscribeGroupsResponse:
        """List unsubscribe groups for a workspace.

        Uses the organization API host (https://api.laneful.net).
        """
        query = params.to_query() if params else None
        return ListUnsubscribeGroupsResponse.from_dict(
            self._make_request(
                "GET", f"/workspaces/{workspace_id}/unsubscribe-groups", params=query
            )
        )

    def create_unsubscribe_group(
        self, workspace_id: int, name: str
    ) -> UnsubscribeGroup:
        """Create an unsubscribe group in a workspace.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._parse_unsubscribe_group(
            self._make_request(
                "POST",
                f"/workspaces/{workspace_id}/unsubscribe-groups",
                {"name": name},
            )
        )

    def update_unsubscribe_group(
        self, workspace_id: int, unsubscribe_group_id: int, name: str
    ) -> UnsubscribeGroup:
        """Update an unsubscribe group.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._parse_unsubscribe_group(
            self._make_request(
                "PATCH",
                f"/workspaces/{workspace_id}/unsubscribe-groups/{unsubscribe_group_id}",
                {"name": name},
            )
        )

    def list_domains(
        self, workspace_id: int, params: Optional[ListDomainsParams] = None
    ) -> ListDomainsResponse:
        """List sending domains for a workspace.

        Uses the organization API host (https://api.laneful.net).
        """
        query = params.to_query() if params else None
        return ListDomainsResponse.from_dict(
            self._make_request(
                "GET", f"/workspaces/{workspace_id}/domains", params=query
            )
        )

    def get_domain(self, workspace_id: int, domain: str) -> Domain:
        """Get a single sending domain by name.

        Uses the organization API host (https://api.laneful.net).
        """
        encoded = self._encode_path(domain)
        return Domain.from_dict(
            self._make_request("GET", f"/workspaces/{workspace_id}/domains/{encoded}")
        )

    def create_domain(self, workspace_id: int, request: CreateDomainRequest) -> Domain:
        """Create a sending domain in a workspace.

        Uses the organization API host (https://api.laneful.net).
        """
        return Domain.from_dict(
            self._make_request(
                "POST", f"/workspaces/{workspace_id}/domains", request.to_dict()
            )
        )

    def update_domain(
        self, workspace_id: int, domain: str, request: UpdateDomainRequest
    ) -> Domain:
        """Update a domain's mutable settings (currently the email track).

        Uses the organization API host (https://api.laneful.net).
        """
        encoded = self._encode_path(domain)
        return Domain.from_dict(
            self._make_request(
                "PATCH",
                f"/workspaces/{workspace_id}/domains/{encoded}",
                request.to_dict(),
            )
        )

    def verify_domain(self, workspace_id: int, domain: str) -> Domain:
        """Trigger DNS verification for a domain.

        Uses the organization API host (https://api.laneful.net).
        """
        encoded = self._encode_path(domain)
        return Domain.from_dict(
            self._make_request(
                "POST", f"/workspaces/{workspace_id}/domains/{encoded}/verify"
            )
        )

    def delete_domain(self, workspace_id: int, domain: str) -> SuccessResponse:
        """Delete a sending domain from a workspace.

        Uses the organization API host (https://api.laneful.net).
        """
        encoded = self._encode_path(domain)
        return SuccessResponse.from_dict(
            self._make_request(
                "DELETE", f"/workspaces/{workspace_id}/domains/{encoded}"
            )
        )

    def list_domain_spam_ratio_radar(
        self, params: Optional[ListDomainSpamRatioRadarParams] = None
    ) -> ListDomainSpamRatioRadarResponse:
        """List domains whose spam complaint ratio reached a critical level.

        Uses the organization API host (https://api.laneful.net).
        """
        query = params.to_query() if params else None
        return ListDomainSpamRatioRadarResponse.from_dict(
            self._make_request(
                "GET", "/analytics/radar/domain-spam-ratio", params=query
            )
        )

    def list_google_postmaster_spam_reports(
        self, params: Optional[ListGooglePostmasterSpamReportsParams] = None
    ) -> ListGooglePostmasterSpamReportsResponse:
        """List daily Google Postmaster Tools spam-rate reports.

        Uses the organization API host (https://api.laneful.net).
        """
        query = params.to_query() if params else None
        return ListGooglePostmasterSpamReportsResponse.from_dict(
            self._make_request(
                "GET", "/analytics/google-postmaster/spam-reports", params=query
            )
        )

    def list_snds_reports(
        self, params: Optional[ListSndsReportsParams] = None
    ) -> ListSndsReportsResponse:
        """List daily Microsoft SNDS reports for the organization's sending IPs.

        Uses the organization API host (https://api.laneful.net).
        """
        query = params.to_query() if params else None
        return ListSndsReportsResponse.from_dict(
            self._make_request("GET", "/analytics/microsoft-snds/reports", params=query)
        )

    def _run(self, call: _Call) -> Any:
        """Send an Organization API call and parse its response."""
        return call.parse(
            self._make_request(
                call.method, call.path, data=call.data, params=call.params
            )
        )

    def list_workspaces(
        self, params: Optional[ListWorkspacesParams] = None
    ) -> ListWorkspacesResponse:
        """List the organization's workspaces.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_workspaces_call(params))  # type: ignore[no-any-return]

    def create_workspace(self, name: str) -> Workspace:
        """Create a workspace.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._create_workspace_call(name))  # type: ignore[no-any-return]

    def update_workspace(self, workspace_id: int, name: str) -> SuccessResponse:
        """Rename a workspace.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._update_workspace_call(workspace_id, name))  # type: ignore[no-any-return]

    def delete_workspace(self, workspace_id: int) -> SuccessResponse:
        """Delete a workspace.

        Its API keys, domains and webhooks are deleted immediately; its remaining data
        (bounces, unsubscribes, groups, templates, logs, settings) 30 days later.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._delete_workspace_call(workspace_id))  # type: ignore[no-any-return]

    def list_lanes(self, params: Optional[ListLanesParams] = None) -> ListLanesResponse:
        """List the organization's lanes.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_lanes_call(params))  # type: ignore[no-any-return]

    def create_ip_lane(self, title: str) -> str:
        """Create an IP lane (its IP is assigned automatically) and return its ID.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._create_ip_lane_call(title))  # type: ignore[no-any-return]

    def create_relay_lane(self, title: str, relay: RelayLane) -> str:
        """Create an SMTP relay lane (set relay.password) and return its ID.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._create_relay_lane_call(title, relay))  # type: ignore[no-any-return]

    def get_lane(self, lane_id: str) -> Lane:
        """Get a lane.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._get_lane_call(lane_id))  # type: ignore[no-any-return]

    def delete_lane(self, lane_id: str) -> SuccessResponse:
        """Delete a lane. Fails with 400 while the lane is in use.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._delete_lane_call(lane_id))  # type: ignore[no-any-return]

    def list_tracks(
        self, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ListTracksResponse:
        """List the organization's tracks (limit: default 50, max 100).

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_tracks_call(cursor, limit))  # type: ignore[no-any-return]

    def create_track(self, request: CreateTrackRequest) -> Track:
        """Create a track, optionally with lanes.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._create_track_call(request))  # type: ignore[no-any-return]

    def get_track(self, track_id: str) -> Track:
        """Get a track.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._get_track_call(track_id))  # type: ignore[no-any-return]

    def update_track(self, track_id: str, request: UpdateTrackRequest) -> Track:
        """Rename a track, add or remove lanes, or replace its tags.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._update_track_call(track_id, request))  # type: ignore[no-any-return]

    def delete_track(self, track_id: str) -> SuccessResponse:
        """Delete a track. Fails with 400 while the track is in use.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._delete_track_call(track_id))  # type: ignore[no-any-return]

    def list_track_lanes(
        self, track_id: str, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> ListLanesResponse:
        """List a track's lanes.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_track_lanes_call(track_id, cursor, limit))  # type: ignore[no-any-return]

    def get_email_usage(self, params: Optional[TimeSeriesParams] = None) -> EmailUsage:
        """How many emails the organization sent, per UTC day or month.

        An email counts as sent when Laneful accepts the send request.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._get_email_usage_call(params))  # type: ignore[no-any-return]

    def get_email_stats(self, params: Optional[TimeSeriesParams] = None) -> EmailStats:
        """Deliveries, bounces, drops, complaints, unsubscribes, opens and clicks, per day or month.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._get_email_stats_call(params))  # type: ignore[no-any-return]

    def list_webhooks(self, workspace_id: int) -> List[WebhookConfig]:
        """List a workspace's webhooks.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_webhooks_call(workspace_id))  # type: ignore[no-any-return]

    def create_webhook(
        self, workspace_id: int, request: WebhookConfigRequest
    ) -> CreateWebhookResponse:
        """Create a webhook (at most 5 per workspace) and return it with its signing secret.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._create_webhook_call(workspace_id, request))  # type: ignore[no-any-return]

    def get_webhook(self, workspace_id: int, webhook_id: int) -> WebhookConfig:
        """Get a webhook.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._get_webhook_call(workspace_id, webhook_id))  # type: ignore[no-any-return]

    def update_webhook(
        self, workspace_id: int, webhook_id: int, request: WebhookConfigRequest
    ) -> WebhookConfig:
        """Replace a webhook's configuration.

        Omitted batch_mode and transformation_type reset to False and "laneful".

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._update_webhook_call(workspace_id, webhook_id, request))  # type: ignore[no-any-return]

    def delete_webhook(self, workspace_id: int, webhook_id: int) -> SuccessResponse:
        """Delete a webhook.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._delete_webhook_call(workspace_id, webhook_id))  # type: ignore[no-any-return]

    def get_webhook_secret(self, workspace_id: int, webhook_id: int) -> str:
        """Read a webhook's signing secret. Read Only organization keys can't call this.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._get_webhook_secret_call(workspace_id, webhook_id))  # type: ignore[no-any-return]

    def list_bounces(
        self, workspace_id: int, params: Optional[ListBouncesParams] = None
    ) -> ListBouncesResponse:
        """List a workspace's bounces.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_bounces_call(workspace_id, params))  # type: ignore[no-any-return]

    def delete_bounces(self, workspace_id: int, emails: List[str]) -> SuccessResponse:
        """Remove addresses from the bounce list, so email is sent to them again.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._delete_bounces_call(workspace_id, emails))  # type: ignore[no-any-return]

    def list_unsubscribes(
        self, workspace_id: int, params: Optional[ListUnsubscribesParams] = None
    ) -> ListUnsubscribesResponse:
        """List a workspace's unsubscribes.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_unsubscribes_call(workspace_id, params))  # type: ignore[no-any-return]

    def delete_unsubscribes(
        self, workspace_id: int, emails: List[str]
    ) -> SuccessResponse:
        """Remove addresses from a workspace's unsubscribe list.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._delete_unsubscribes_call(workspace_id, emails))  # type: ignore[no-any-return]

    def list_api_keys(self, workspace_id: int) -> List[ApiKey]:
        """List a workspace's API keys (without their secrets).

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_api_keys_call(workspace_id))  # type: ignore[no-any-return]

    def create_api_key(self, workspace_id: int, request: ApiKeyRequest) -> ApiKey:
        """Create an API key. The returned key is the only time the secret is returned.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._create_api_key_call(workspace_id, request))  # type: ignore[no-any-return]

    def get_api_key(self, workspace_id: int, api_key_id: str) -> ApiKey:
        """Get an API key (without its secret).

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._get_api_key_call(workspace_id, api_key_id))  # type: ignore[no-any-return]

    def update_api_key(
        self, workspace_id: int, api_key_id: str, request: ApiKeyRequest
    ) -> ApiKey:
        """Change an API key's name, track or allowed IPs.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._update_api_key_call(workspace_id, api_key_id, request))  # type: ignore[no-any-return]

    def delete_api_key(self, workspace_id: int, api_key_id: str) -> SuccessResponse:
        """Delete an API key.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._delete_api_key_call(workspace_id, api_key_id))  # type: ignore[no-any-return]

    def list_domain_fleet_radar(
        self, params: Optional[ListDomainFleetRadarParams] = None
    ) -> ListDomainFleetRadarResponse:
        """Deliverability health of every sending domain, with the evidence behind it.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_domain_fleet_radar_call(params))  # type: ignore[no-any-return]

    def get_queue_depth(self, track_id: Optional[str] = None) -> QueueDepth:
        """Mail queued for delivery per track and mailbox provider (enterprise only).

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._get_queue_depth_call(track_id))  # type: ignore[no-any-return]

    def list_google_postmaster_domain_stats(
        self, params: Optional[GooglePostmasterParams] = None
    ) -> ListGooglePostmasterDomainStatsResponse:
        """Daily Google Postmaster Tools stats (spam, rejection, auth and TLS rates).

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_google_postmaster_domain_stats_call(params))  # type: ignore[no-any-return]

    def list_google_postmaster_compliance_reports(
        self, params: Optional[GooglePostmasterParams] = None
    ) -> ListGooglePostmasterComplianceReportsResponse:
        """Google Postmaster verdicts on the Gmail bulk-sender requirements.

        Uses the organization API host (https://api.laneful.net).
        """
        return self._run(self._list_google_postmaster_compliance_reports_call(params))  # type: ignore[no-any-return]

    def close(self) -> None:
        """Close the HTTP session."""
        self.session.close()

    def __enter__(self) -> "LanefulClient":
        """Context manager entry."""
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Context manager exit."""
        self.close()
