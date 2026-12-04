"""Tests for the Organization API calls of both clients."""

import asyncio
import json
from unittest.mock import AsyncMock, Mock, patch

import pytest

from laneful import (
    Address,
    ApiKeyRequest,
    CreateTrackRequest,
    DropReason,
    Email,
    GooglePostmasterParams,
    DEFAULT_ORG_BASE_URL,
    LanefulClient,
    LanefulOrgClient,
    ListBouncesParams,
    ListDomainFleetRadarParams,
    ListLanesParams,
    ListUnsubscribesParams,
    ListWorkspacesParams,
    MailSettings,
    RelayLane,
    TimeSeriesParams,
    UpdateTrackRequest,
    WebhookConfigRequest,
    WebhookEvent,
)
from laneful.exceptions import LanefulAPIError

try:
    from laneful import AsyncLanefulClient, AsyncLanefulOrgClient

    HAS_ASYNC = AsyncLanefulOrgClient is not None
except ImportError:  # pragma: no cover
    HAS_ASYNC = False

# (name, call, method, path, params, json)
CASES = [
    (
        "list_workspaces",
        lambda c: c.list_workspaces(ListWorkspacesParams(limit=10, filter_name="prod")),
        "GET",
        "/workspaces",
        [("limit", "10"), ("filter[name]", "prod")],
        None,
    ),
    (
        "create_workspace",
        lambda c: c.create_workspace("w"),
        "POST",
        "/workspaces",
        None,
        {"name": "w"},
    ),
    (
        "update_workspace",
        lambda c: c.update_workspace(3, "w"),
        "PUT",
        "/workspaces",
        None,
        {"workspace_id": 3, "name": "w"},
    ),
    (
        "delete_workspace",
        lambda c: c.delete_workspace(3),
        "DELETE",
        "/workspaces/3",
        None,
        None,
    ),
    (
        "list_lanes",
        lambda c: c.list_lanes(ListLanesParams(lane_type="relay")),
        "GET",
        "/lanes",
        [("type", "relay")],
        None,
    ),
    (
        "create_ip_lane",
        lambda c: c.create_ip_lane("t"),
        "POST",
        "/lanes",
        None,
        {"title": "t", "ip_lane": {}},
    ),
    (
        "create_relay_lane",
        lambda c: c.create_relay_lane(
            "t", RelayLane("h", "u", 465, use_tls=True, password="p")
        ),
        "POST",
        "/lanes",
        None,
        {
            "title": "t",
            "relay_lane": {
                "hostname": "h",
                "username": "u",
                "password": "p",
                "port": 465,
                "use_tls": True,
            },
        },
    ),
    ("get_lane", lambda c: c.get_lane("l1"), "GET", "/lanes/l1", None, None),
    ("delete_lane", lambda c: c.delete_lane("l1"), "DELETE", "/lanes/l1", None, None),
    (
        "list_tracks",
        lambda c: c.list_tracks(cursor="c"),
        "GET",
        "/tracks",
        [("cursor", "c")],
        None,
    ),
    (
        "create_track",
        lambda c: c.create_track(CreateTrackRequest("t", lane_ids=["l1"])),
        "POST",
        "/tracks",
        None,
        {"title": "t", "lane_ids": ["l1"]},
    ),
    ("get_track", lambda c: c.get_track("t1"), "GET", "/tracks/t1", None, None),
    (
        "update_track",
        lambda c: c.update_track(
            "t1", UpdateTrackRequest(add_lane_ids=["l2"], tags=[])
        ),
        "PATCH",
        "/tracks/t1",
        None,
        {"add_lane_ids": ["l2"], "tags": []},
    ),
    (
        "delete_track",
        lambda c: c.delete_track("t1"),
        "DELETE",
        "/tracks/t1",
        None,
        None,
    ),
    (
        "list_track_lanes",
        lambda c: c.list_track_lanes("t1", limit=5),
        "GET",
        "/tracks/t1/lanes",
        [("limit", "5")],
        None,
    ),
    (
        "get_email_usage",
        lambda c: c.get_email_usage(
            TimeSeriesParams(
                workspace_ids=[1, 2], start_date="2026-11-01", granularity="month"
            )
        ),
        "GET",
        "/usage/emails",
        [
            ("workspace_ids", "1"),
            ("workspace_ids", "2"),
            ("start_date", "2026-11-01"),
            ("granularity", "month"),
        ],
        None,
    ),
    (
        "get_email_stats",
        lambda c: c.get_email_stats(),
        "GET",
        "/stats/emails",
        None,
        None,
    ),
    (
        "list_webhooks",
        lambda c: c.list_webhooks(1),
        "GET",
        "/workspaces/1/webhooks",
        None,
        None,
    ),
    (
        "create_webhook",
        lambda c: c.create_webhook(1, WebhookConfigRequest("https://x")),
        "POST",
        "/workspaces/1/webhooks",
        None,
        {"webhook_url": "https://x", "event_types": []},
    ),
    (
        "get_webhook",
        lambda c: c.get_webhook(1, 9),
        "GET",
        "/workspaces/1/webhooks/9",
        None,
        None,
    ),
    (
        "update_webhook",
        lambda c: c.update_webhook(
            1, 9, WebhookConfigRequest("https://x", ["bounce"], True, "sendgrid")
        ),
        "PATCH",
        "/workspaces/1/webhooks/9",
        None,
        {
            "webhook_url": "https://x",
            "event_types": ["bounce"],
            "batch_mode": True,
            "transformation_type": "sendgrid",
        },
    ),
    (
        "delete_webhook",
        lambda c: c.delete_webhook(1, 9),
        "DELETE",
        "/workspaces/1/webhooks/9",
        None,
        None,
    ),
    (
        "get_webhook_secret",
        lambda c: c.get_webhook_secret(1, 9),
        "GET",
        "/workspaces/1/webhooks/9/secret",
        None,
        None,
    ),
    (
        "list_bounces",
        lambda c: c.list_bounces(1, ListBouncesParams(email="a@b.c")),
        "GET",
        "/workspaces/1/bounces",
        [("email", "a@b.c")],
        None,
    ),
    (
        "delete_bounces",
        lambda c: c.delete_bounces(1, ["a@b.c"]),
        "DELETE",
        "/workspaces/1/bounces",
        None,
        {"emails": ["a@b.c"]},
    ),
    (
        "list_unsubscribes",
        lambda c: c.list_unsubscribes(
            1, ListUnsubscribesParams(unsubscribe_group_id=4)
        ),
        "GET",
        "/workspaces/1/unsubscribes",
        [("unsubscribe_group_id", "4")],
        None,
    ),
    (
        "delete_unsubscribes",
        lambda c: c.delete_unsubscribes(1, ["a@b.c"]),
        "DELETE",
        "/workspaces/1/unsubscribes",
        None,
        {"emails": ["a@b.c"]},
    ),
    (
        "list_api_keys",
        lambda c: c.list_api_keys(1),
        "GET",
        "/workspaces/1/api_keys",
        None,
        None,
    ),
    (
        "create_api_key",
        lambda c: c.create_api_key(1, ApiKeyRequest(name="k", track_id="t1")),
        "POST",
        "/workspaces/1/api_keys",
        None,
        {"name": "k", "track_id": "t1"},
    ),
    (
        "get_api_key",
        lambda c: c.get_api_key(1, "k1"),
        "GET",
        "/workspaces/1/api_keys/k1",
        None,
        None,
    ),
    (
        "update_api_key",
        lambda c: c.update_api_key(1, "k1", ApiKeyRequest(allowed_ips=[])),
        "PATCH",
        "/workspaces/1/api_keys/k1",
        None,
        {"allowed_ips": []},
    ),
    (
        "delete_api_key",
        lambda c: c.delete_api_key(1, "k1"),
        "DELETE",
        "/workspaces/1/api_keys/k1",
        None,
        None,
    ),
    (
        "list_domain_fleet_radar",
        lambda c: c.list_domain_fleet_radar(ListDomainFleetRadarParams(days=7)),
        "GET",
        "/analytics/radar/domain-fleet",
        [("days", "7")],
        None,
    ),
    (
        "get_queue_depth",
        lambda c: c.get_queue_depth("t1"),
        "GET",
        "/analytics/queue-depth",
        [("track_id", "t1")],
        None,
    ),
    (
        "list_google_postmaster_domain_stats",
        lambda c: c.list_google_postmaster_domain_stats(
            GooglePostmasterParams(domain="example.com", end_date="2026-11-01")
        ),
        "GET",
        "/analytics/google-postmaster/domain-stats",
        [("domain", "example.com"), ("end_date", "2026-11-01")],
        None,
    ),
    (
        "list_google_postmaster_compliance_reports",
        lambda c: c.list_google_postmaster_compliance_reports(
            GooglePostmasterParams(latest_only=True)
        ),
        "GET",
        "/analytics/google-postmaster/compliance-reports",
        [("latest_only", "true")],
        None,
    ),
]


def _response(body, status=200):
    response = Mock()
    response.status_code = status
    response.ok = status < 400
    response.text = json.dumps(body)
    return response


@pytest.mark.parametrize(
    "name,call,method,path,params,body", CASES, ids=[c[0] for c in CASES]
)
@patch("requests.Session.request")
def test_sync_requests(mock_request, name, call, method, path, params, body):
    mock_request.return_value = _response({})
    call(LanefulOrgClient("token"))
    kwargs = mock_request.call_args[1]
    assert kwargs["method"] == method
    assert kwargs["url"] == "https://api.laneful.net/v1" + path
    assert (kwargs["params"] or None) == params
    assert kwargs["json"] == body


@pytest.mark.skipif(not HAS_ASYNC, reason="aiohttp not available")
@pytest.mark.parametrize(
    "name,call,method,path,params,body", CASES, ids=[c[0] for c in CASES]
)
def test_async_requests(name, call, method, path, params, body):
    client = AsyncLanefulOrgClient("token")
    client._make_request = AsyncMock(return_value={})
    asyncio.run(call(client))
    client._make_request.assert_awaited_once_with(
        method, path, data=body, params=params
    )


@patch("requests.Session.request")
def test_decodes_new_responses(mock_request):
    client = LanefulOrgClient("token")

    mock_request.return_value = _response(
        {
            "domain": "example.com",
            "dns_records": [
                {
                    "purpose": "dmarc",
                    "type": "TXT",
                    "name": "_dmarc.example.com.",
                    "value": "v=DMARC1;p=none;",
                    "required": True,
                    "verified": True,
                    "status": "verified",
                    "reports_to_laneful": False,
                }
            ],
        }
    )
    record = client.verify_domain(1, "example.com").dns_records[0]
    assert (record.purpose, record.status, record.reports_to_laneful) == (
        "dmarc",
        "verified",
        False,
    )

    mock_request.return_value = _response(
        {
            "webhook": {"webhook_id": 9, "webhook_url": "https://x"},
            "signing_secret": "s3cr3t",
        }
    )
    created = client.create_webhook(1, WebhookConfigRequest("https://x"))
    assert created.signing_secret == "s3cr3t" and created.webhook.webhook_id == 9

    mock_request.return_value = _response(
        {
            "start_date": "2026-11-01",
            "end_date": "2026-11-01",
            "granularity": "day",
            "total": {"sent": 5, "delivered": 4},
            "stats": [
                {
                    "start_date": "2026-11-01",
                    "end_date": "2026-11-01",
                    "sent": 5,
                    "opens": 2,
                }
            ],
        }
    )
    stats = client.get_email_stats()
    assert stats.total.delivered == 4 and stats.stats[0].opens == 2

    mock_request.return_value = _response(
        {
            "enabled": True,
            "complete": False,
            "tracks": {"t1": {"total": 120, "isp": {"Gmail": 80}}},
        }
    )
    depth = client.get_queue_depth()
    assert depth.tracks["t1"].isp == {"Gmail": 80} and depth.complete is False

    mock_request.return_value = _response(
        {
            "domains": [
                {
                    "domain": "example.com",
                    "workspace_id": None,
                    "health": "critical",
                    "first_in_band_at": "2026-11-02",
                }
            ],
            "next_cursor": "n",
        }
    )
    fleet = client.list_domain_fleet_radar()
    assert fleet.domains[0].workspace_id is None and fleet.next_cursor == "n"

    mock_request.return_value = _response(
        {"api_key": {"api_key_id": "k1", "key": "secret"}}
    )
    assert client.create_api_key(1, ApiKeyRequest("k", "t1")).key == "secret"


@patch("requests.Session.request")
def test_verify_domain_raises_status(mock_request):
    mock_request.return_value = _response({"error": "not issued yet"}, status=503)
    with pytest.raises(LanefulAPIError) as excinfo:
        LanefulOrgClient("token").verify_domain(
            1, "example.com"
        )
    assert excinfo.value.status_code == 503


@pytest.mark.parametrize(
    "status,body,expected",
    [
        (400, {"message": "request body has an error"}, "request body has an error"),
        (
            400,
            {"error": "relay_auth_failed", "message": "SMTP authentication failed"},
            "relay_auth_failed: SMTP authentication failed",
        ),
        (404, {"code": 404, "error": "Workspace not found"}, "Workspace not found"),
    ],
)
@patch("requests.Session.request")
def test_api_error_reads_error_and_message(mock_request, status, body, expected):
    mock_request.return_value = _response(body, status=status)
    with pytest.raises(LanefulAPIError) as excinfo:
        LanefulOrgClient("token").delete_workspace(9)
    assert excinfo.value.status_code == status
    assert excinfo.value.message == expected


@patch("requests.Session.request")
def test_skip_suppressions(mock_request):
    mock_request.return_value = _response({"status": "accepted"})
    LanefulClient("https://x.send.laneful.net", "token").send_email(
        Email(
            from_address=Address("a@example.com"),
            to=[Address("b@example.com")],
            subject="s",
            text_content="t",
        ),
        MailSettings(skip_suppressions=True),
    )
    assert (
        mock_request.call_args[1]["json"]["mail_settings"]["skip_suppressions"] is True
    )


def test_drop_reason_and_queue_time():
    drop = WebhookEvent.from_dict({"event": "drop", "reason": "suppressed"})
    assert DropReason(drop.data["reason"]) is DropReason.SUPPRESSED
    delivery = WebhookEvent.from_dict({"event": "delivery", "queue_time_sec": 3})
    assert delivery.data["queue_time_sec"] == 3


def test_org_client_defaults_to_org_host():
    assert DEFAULT_ORG_BASE_URL == "https://api.laneful.net"
    assert LanefulOrgClient("token").base_url == DEFAULT_ORG_BASE_URL
    assert LanefulOrgClient("token", base_url="http://localhost").base_url == (
        "http://localhost"
    )


def test_clients_keep_their_own_methods():
    assert not hasattr(LanefulClient, "list_domains")
    assert not hasattr(LanefulOrgClient, "send_email")


@pytest.mark.skipif(not HAS_ASYNC, reason="aiohttp not available")
def test_async_clients_keep_their_own_methods():
    assert not hasattr(AsyncLanefulClient, "list_domains")
    assert not hasattr(AsyncLanefulOrgClient, "send_email")
    assert AsyncLanefulOrgClient("token").base_url == DEFAULT_ORG_BASE_URL
