"""Request descriptions for the Organization API calls shared by both clients."""

from typing import Any, Callable, Dict, List, NamedTuple, Optional
from urllib.parse import quote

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
    QueryItems,
    QueueDepth,
    RelayLane,
    SuccessResponse,
    TimeSeriesParams,
    Track,
    UpdateTrackRequest,
    WebhookConfig,
    WebhookConfigRequest,
    Workspace,
    _page,
    _query_value,
)


class _Call(NamedTuple):
    """One API request and how to parse its response."""

    method: str
    path: str
    data: Optional[Dict[str, Any]] = None
    params: Optional[QueryItems] = None
    parse: Callable[[Dict[str, Any]], Any] = lambda data: data


def _quote(value: str) -> str:
    return quote(value, safe="")


def _lane_id(data: Dict[str, Any]) -> str:
    return str(data.get("lane_id") or "")


def _signing_secret(data: Dict[str, Any]) -> str:
    return str(data.get("signing_secret") or "")


def _webhooks(data: Dict[str, Any]) -> List[WebhookConfig]:
    return [
        WebhookConfig.from_dict(w)
        for w in data.get("webhooks") or []
        if isinstance(w, dict)
    ]


def _api_keys(data: Dict[str, Any]) -> List[ApiKey]:
    return [
        ApiKey.from_dict(k) for k in data.get("api_keys") or [] if isinstance(k, dict)
    ]


class OrgCallsMixin:
    """Builds the Organization API requests; the clients send them with _run."""

    def _list_workspaces_call(
        self, params: Optional[ListWorkspacesParams] = None
    ) -> _Call:
        return _Call(
            "GET",
            "/workspaces",
            params=params.to_query() if params else None,
            parse=ListWorkspacesResponse.from_dict,
        )

    def _create_workspace_call(self, name: str) -> _Call:
        return _Call("POST", "/workspaces", {"name": name}, parse=Workspace.from_dict)

    def _update_workspace_call(self, workspace_id: int, name: str) -> _Call:
        return _Call(
            "PUT",
            "/workspaces",
            {"workspace_id": workspace_id, "name": name},
            parse=SuccessResponse.from_dict,
        )

    def _delete_workspace_call(self, workspace_id: int) -> _Call:
        return _Call(
            "DELETE", f"/workspaces/{workspace_id}", parse=SuccessResponse.from_dict
        )

    def _list_lanes_call(self, params: Optional[ListLanesParams] = None) -> _Call:
        return _Call(
            "GET",
            "/lanes",
            params=params.to_query() if params else None,
            parse=ListLanesResponse.from_dict,
        )

    def _create_ip_lane_call(self, title: str) -> _Call:
        return _Call("POST", "/lanes", {"title": title, "ip_lane": {}}, parse=_lane_id)

    def _create_relay_lane_call(self, title: str, relay: RelayLane) -> _Call:
        return _Call(
            "POST",
            "/lanes",
            {"title": title, "relay_lane": relay.to_dict()},
            parse=_lane_id,
        )

    def _get_lane_call(self, lane_id: str) -> _Call:
        return _Call("GET", f"/lanes/{_quote(lane_id)}", parse=Lane.from_dict)

    def _delete_lane_call(self, lane_id: str) -> _Call:
        return _Call(
            "DELETE", f"/lanes/{_quote(lane_id)}", parse=SuccessResponse.from_dict
        )

    def _list_tracks_call(
        self, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> _Call:
        return _Call(
            "GET",
            "/tracks",
            params=_page(cursor, limit),
            parse=ListTracksResponse.from_dict,
        )

    def _create_track_call(self, request: CreateTrackRequest) -> _Call:
        return _Call("POST", "/tracks", request.to_dict(), parse=Track.from_dict)

    def _get_track_call(self, track_id: str) -> _Call:
        return _Call("GET", f"/tracks/{_quote(track_id)}", parse=Track.from_dict)

    def _update_track_call(self, track_id: str, request: UpdateTrackRequest) -> _Call:
        return _Call(
            "PATCH",
            f"/tracks/{_quote(track_id)}",
            request.to_dict(),
            parse=Track.from_dict,
        )

    def _delete_track_call(self, track_id: str) -> _Call:
        return _Call(
            "DELETE", f"/tracks/{_quote(track_id)}", parse=SuccessResponse.from_dict
        )

    def _list_track_lanes_call(
        self, track_id: str, cursor: Optional[str] = None, limit: Optional[int] = None
    ) -> _Call:
        return _Call(
            "GET",
            f"/tracks/{_quote(track_id)}/lanes",
            params=_page(cursor, limit),
            parse=ListLanesResponse.from_dict,
        )

    def _get_email_usage_call(self, params: Optional[TimeSeriesParams] = None) -> _Call:
        return _Call(
            "GET",
            "/usage/emails",
            params=params.to_query() if params else None,
            parse=EmailUsage.from_dict,
        )

    def _get_email_stats_call(self, params: Optional[TimeSeriesParams] = None) -> _Call:
        return _Call(
            "GET",
            "/stats/emails",
            params=params.to_query() if params else None,
            parse=EmailStats.from_dict,
        )

    def _list_webhooks_call(self, workspace_id: int) -> _Call:
        return _Call("GET", f"/workspaces/{workspace_id}/webhooks", parse=_webhooks)

    def _create_webhook_call(
        self, workspace_id: int, request: WebhookConfigRequest
    ) -> _Call:
        return _Call(
            "POST",
            f"/workspaces/{workspace_id}/webhooks",
            request.to_dict(),
            parse=CreateWebhookResponse.from_dict,
        )

    def _get_webhook_call(self, workspace_id: int, webhook_id: int) -> _Call:
        return _Call(
            "GET",
            f"/workspaces/{workspace_id}/webhooks/{webhook_id}",
            parse=WebhookConfig.from_dict,
        )

    def _update_webhook_call(
        self, workspace_id: int, webhook_id: int, request: WebhookConfigRequest
    ) -> _Call:
        return _Call(
            "PATCH",
            f"/workspaces/{workspace_id}/webhooks/{webhook_id}",
            request.to_dict(),
            parse=WebhookConfig.from_dict,
        )

    def _delete_webhook_call(self, workspace_id: int, webhook_id: int) -> _Call:
        return _Call(
            "DELETE",
            f"/workspaces/{workspace_id}/webhooks/{webhook_id}",
            parse=SuccessResponse.from_dict,
        )

    def _get_webhook_secret_call(self, workspace_id: int, webhook_id: int) -> _Call:
        return _Call(
            "GET",
            f"/workspaces/{workspace_id}/webhooks/{webhook_id}/secret",
            parse=_signing_secret,
        )

    def _list_bounces_call(
        self, workspace_id: int, params: Optional[ListBouncesParams] = None
    ) -> _Call:
        return _Call(
            "GET",
            f"/workspaces/{workspace_id}/bounces",
            params=params.to_query() if params else None,
            parse=ListBouncesResponse.from_dict,
        )

    def _delete_bounces_call(self, workspace_id: int, emails: List[str]) -> _Call:
        return _Call(
            "DELETE",
            f"/workspaces/{workspace_id}/bounces",
            {"emails": list(emails)},
            parse=SuccessResponse.from_dict,
        )

    def _list_unsubscribes_call(
        self, workspace_id: int, params: Optional[ListUnsubscribesParams] = None
    ) -> _Call:
        return _Call(
            "GET",
            f"/workspaces/{workspace_id}/unsubscribes",
            params=params.to_query() if params else None,
            parse=ListUnsubscribesResponse.from_dict,
        )

    def _delete_unsubscribes_call(self, workspace_id: int, emails: List[str]) -> _Call:
        return _Call(
            "DELETE",
            f"/workspaces/{workspace_id}/unsubscribes",
            {"emails": list(emails)},
            parse=SuccessResponse.from_dict,
        )

    def _list_api_keys_call(self, workspace_id: int) -> _Call:
        return _Call("GET", f"/workspaces/{workspace_id}/api_keys", parse=_api_keys)

    def _create_api_key_call(self, workspace_id: int, request: ApiKeyRequest) -> _Call:
        return _Call(
            "POST",
            f"/workspaces/{workspace_id}/api_keys",
            request.to_dict(),
            parse=ApiKey.from_dict,
        )

    def _get_api_key_call(self, workspace_id: int, api_key_id: str) -> _Call:
        return _Call(
            "GET",
            f"/workspaces/{workspace_id}/api_keys/{_quote(api_key_id)}",
            parse=ApiKey.from_dict,
        )

    def _update_api_key_call(
        self, workspace_id: int, api_key_id: str, request: ApiKeyRequest
    ) -> _Call:
        return _Call(
            "PATCH",
            f"/workspaces/{workspace_id}/api_keys/{_quote(api_key_id)}",
            request.to_dict(),
            parse=ApiKey.from_dict,
        )

    def _delete_api_key_call(self, workspace_id: int, api_key_id: str) -> _Call:
        return _Call(
            "DELETE",
            f"/workspaces/{workspace_id}/api_keys/{_quote(api_key_id)}",
            parse=SuccessResponse.from_dict,
        )

    def _list_domain_fleet_radar_call(
        self, params: Optional[ListDomainFleetRadarParams] = None
    ) -> _Call:
        return _Call(
            "GET",
            "/analytics/radar/domain-fleet",
            params=params.to_query() if params else None,
            parse=ListDomainFleetRadarResponse.from_dict,
        )

    def _get_queue_depth_call(self, track_id: Optional[str] = None) -> _Call:
        return _Call(
            "GET",
            "/analytics/queue-depth",
            params=_query_value("track_id", track_id),
            parse=QueueDepth.from_dict,
        )

    def _list_google_postmaster_domain_stats_call(
        self, params: Optional[GooglePostmasterParams] = None
    ) -> _Call:
        return _Call(
            "GET",
            "/analytics/google-postmaster/domain-stats",
            params=params.to_query() if params else None,
            parse=ListGooglePostmasterDomainStatsResponse.from_dict,
        )

    def _list_google_postmaster_compliance_reports_call(
        self, params: Optional[GooglePostmasterParams] = None
    ) -> _Call:
        return _Call(
            "GET",
            "/analytics/google-postmaster/compliance-reports",
            params=params.to_query() if params else None,
            parse=ListGooglePostmasterComplianceReportsResponse.from_dict,
        )
