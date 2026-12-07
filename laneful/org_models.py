"""Organization API models."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

QueryItems = List[Tuple[str, str]]


def _query_value(key: str, value: Optional[Any]) -> QueryItems:
    if value is None or value == "":
        return []
    return [(key, str(value))]


def _query_limit(limit: Optional[int]) -> QueryItems:
    if limit is not None and limit > 0:
        return [("limit", str(limit))]
    return []


@dataclass
class UnsubscribeGroup:
    """An unsubscribe group in a workspace."""

    unsubscribe_group_id: int
    name: str
    created_at: int = 0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UnsubscribeGroup":
        """Create from API response data."""
        return cls(
            unsubscribe_group_id=int(data.get("unsubscribe_group_id") or 0),
            name=str(data.get("name") or ""),
            created_at=int(data.get("created_at") or 0),
        )


@dataclass
class ListUnsubscribeGroupsResponse:
    """Paginated list of unsubscribe groups."""

    unsubscribe_groups: List[UnsubscribeGroup] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListUnsubscribeGroupsResponse":
        """Create from API response data."""
        groups = [
            UnsubscribeGroup.from_dict(item)
            for item in data.get("unsubscribe_groups") or []
        ]
        return cls(unsubscribe_groups=groups, next_cursor=data.get("next_cursor"))


@dataclass
class ListUnsubscribeGroupsParams:
    """Query parameters for listing unsubscribe groups."""

    cursor: Optional[str] = None
    limit: Optional[int] = None
    search: Optional[str] = None

    def to_query(self) -> QueryItems:
        """Build query string items."""
        return (
            _query_value("cursor", self.cursor)
            + _query_limit(self.limit)
            + _query_value("search", self.search)
        )


@dataclass
class Domain:
    """A sending domain and its verification state."""

    domain: str
    tracking: str = ""
    return_path: str = ""
    verified: bool = False
    tracking_verified: bool = False
    return_path_verified: bool = False
    dkim1_verified: bool = False
    dkim2_verified: bool = False
    dmarc_verified: bool = False
    require_tls: bool = False
    email_track_id: str = ""
    #: DNS records to publish for this domain, with whether each passed the last
    #: verification.
    dns_records: List["DnsRecord"] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Domain":
        """Create from API response data."""
        payload = data.get("domain") if isinstance(data.get("domain"), dict) else data
        if not isinstance(payload, dict):
            payload = data
        return cls(
            domain=str(payload.get("domain") or ""),
            tracking=str(payload.get("tracking") or ""),
            return_path=str(payload.get("return_path") or ""),
            verified=payload.get("verified") is True,
            tracking_verified=payload.get("tracking_verified") is True,
            return_path_verified=payload.get("return_path_verified") is True,
            dkim1_verified=payload.get("dkim1_verified") is True,
            dkim2_verified=payload.get("dkim2_verified") is True,
            dmarc_verified=payload.get("dmarc_verified") is True,
            require_tls=payload.get("require_tls") is True,
            email_track_id=str(payload.get("email_track_id") or ""),
            dns_records=[
                DnsRecord.from_dict(item) for item in payload.get("dns_records") or []
            ],
        )


@dataclass
class DnsRecord:
    """A DNS record a domain needs.

    Names and CNAME values are fully qualified and end with a dot; TXT values are the
    literal record content. ``purpose`` is ``return_path``, ``dkim1``, ``dkim2``,
    ``dmarc`` or ``tracking`` (the only optional one, for open and click tracking).
    For ``dmarc`` the value is a suggested record: if the domain already has one, keep
    it (only one may exist). ``status`` (``verified``, ``missing``, ``invalid`` or
    ``multiple_records``) and ``reports_to_laneful`` (dmarc only) are returned only by
    verify_domain.
    """

    purpose: str
    type: str
    name: str
    value: str
    required: bool = False
    verified: bool = False
    status: Optional[str] = None
    reports_to_laneful: Optional[bool] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DnsRecord":
        """Create from API response data."""
        reports = data.get("reports_to_laneful")
        return cls(
            purpose=str(data.get("purpose") or ""),
            type=str(data.get("type") or ""),
            name=str(data.get("name") or ""),
            value=str(data.get("value") or ""),
            required=data.get("required") is True,
            verified=data.get("verified") is True,
            status=data.get("status"),
            reports_to_laneful=reports if isinstance(reports, bool) else None,
        )


@dataclass
class ListDomainsResponse:
    """Paginated list of sending domains."""

    domains: List[Domain] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListDomainsResponse":
        """Create from API response data."""
        pagination = data.get("pagination") or {}
        return cls(
            domains=[Domain.from_dict(item) for item in data.get("domains") or []],
            next_cursor=pagination.get("next_cursor"),
        )


@dataclass
class ListDomainsParams:
    """Query parameters for listing domains."""

    cursor: Optional[str] = None
    limit: Optional[int] = None
    filter_domain: Optional[str] = None

    def to_query(self) -> QueryItems:
        """Build query string items."""
        return (
            _query_value("cursor", self.cursor)
            + _query_limit(self.limit)
            + _query_value("filter[domain]", self.filter_domain)
        )


@dataclass
class CreateDomainRequest:
    """Request body for creating a sending domain."""

    domain: str
    tracking: str
    return_path: str
    require_tls: Optional[bool] = None
    email_track_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API requests."""
        result: Dict[str, Any] = {
            "domain": self.domain,
            "tracking": self.tracking,
            "return_path": self.return_path,
        }
        if self.require_tls is not None:
            result["require_tls"] = self.require_tls
        if self.email_track_id:
            result["email_track_id"] = self.email_track_id
        return result


@dataclass
class UpdateDomainRequest:
    """Request body for updating a domain's mutable settings.

    Pass a track ID to set the email track, an empty string to clear it,
    or None to leave it unchanged.
    """

    email_track_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API requests."""
        if self.email_track_id is None:
            return {}
        return {"email_track_id": self.email_track_id}


@dataclass
class SuccessResponse:
    """Generic success message from mutating endpoints."""

    message: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SuccessResponse":
        """Create from API response data."""
        return cls(message=str(data.get("message") or ""))


@dataclass
class DomainSpamRatioRadar:
    """A sending domain whose spam complaint ratio reached a critical level."""

    workspace_id: int
    domain: str
    esp: str
    spam_ratio: float
    date: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DomainSpamRatioRadar":
        """Create from API response data."""
        return cls(
            workspace_id=int(data.get("workspace_id") or 0),
            domain=str(data.get("domain") or ""),
            esp=str(data.get("esp") or ""),
            spam_ratio=float(data.get("spam_ratio") or 0),
            date=str(data.get("date") or ""),
        )


@dataclass
class ListDomainSpamRatioRadarResponse:
    """Paginated list of domain spam-ratio radar entries."""

    radar: List[DomainSpamRatioRadar] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListDomainSpamRatioRadarResponse":
        """Create from API response data."""
        return cls(
            radar=[
                DomainSpamRatioRadar.from_dict(item) for item in data.get("radar") or []
            ],
            next_cursor=data.get("next_cursor"),
        )


@dataclass
class ListDomainSpamRatioRadarParams:
    """Query parameters for listing domain spam-ratio radar entries."""

    workspace_ids: List[int] = field(default_factory=list)
    domain: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    cursor: Optional[str] = None
    limit: Optional[int] = None

    def to_query(self) -> QueryItems:
        """Build query string items (repeated workspace_ids keys)."""
        items: QueryItems = [
            ("workspace_ids", str(workspace_id)) for workspace_id in self.workspace_ids
        ]
        return (
            items
            + _query_value("domain", self.domain)
            + _query_value("start_date", self.start_date)
            + _query_value("end_date", self.end_date)
            + _query_value("cursor", self.cursor)
            + _query_limit(self.limit)
        )


@dataclass
class GooglePostmasterSpamReport:
    """A daily Gmail spam-rate report from Google Postmaster Tools."""

    workspace_id: int
    domain: str
    date: str
    spam_ratio: float

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GooglePostmasterSpamReport":
        """Create from API response data."""
        return cls(
            workspace_id=int(data.get("workspace_id") or 0),
            domain=str(data.get("domain") or ""),
            date=str(data.get("date") or ""),
            spam_ratio=float(data.get("spam_ratio") or 0),
        )


@dataclass
class ListGooglePostmasterSpamReportsResponse:
    """Paginated list of Google Postmaster spam reports."""

    spam_reports: List[GooglePostmasterSpamReport] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(
        cls, data: Dict[str, Any]
    ) -> "ListGooglePostmasterSpamReportsResponse":
        """Create from API response data."""
        return cls(
            spam_reports=[
                GooglePostmasterSpamReport.from_dict(item)
                for item in data.get("spam_reports") or []
            ],
            next_cursor=data.get("next_cursor"),
        )


@dataclass
class ListGooglePostmasterSpamReportsParams:
    """Query parameters for listing Google Postmaster spam reports."""

    workspace_ids: List[int] = field(default_factory=list)
    domain: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    cursor: Optional[str] = None
    limit: Optional[int] = None

    def to_query(self) -> QueryItems:
        """Build query string items (repeated workspace_ids keys)."""
        items: QueryItems = [
            ("workspace_ids", str(workspace_id)) for workspace_id in self.workspace_ids
        ]
        return (
            items
            + _query_value("domain", self.domain)
            + _query_value("start_date", self.start_date)
            + _query_value("end_date", self.end_date)
            + _query_value("cursor", self.cursor)
            + _query_limit(self.limit)
        )


@dataclass
class SndsReport:
    """A daily Microsoft SNDS report for a sending IP."""

    FILTER_UNKNOWN = ""
    FILTER_GREEN = "GREEN"
    FILTER_YELLOW = "YELLOW"
    FILTER_RED = "RED"

    ip: str
    date: str
    rcpt_commands: int
    data_commands: int
    message_recipients: int
    filter_result: str
    complaint_rate: float
    trap_hits: int

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SndsReport":
        """Create from API response data."""
        return cls(
            ip=str(data.get("ip") or ""),
            date=str(data.get("date") or ""),
            rcpt_commands=int(data.get("rcpt_commands") or 0),
            data_commands=int(data.get("data_commands") or 0),
            message_recipients=int(data.get("message_recipients") or 0),
            filter_result=str(data.get("filter_result") or cls.FILTER_UNKNOWN),
            complaint_rate=float(data.get("complaint_rate") or 0),
            trap_hits=int(data.get("trap_hits") or 0),
        )


@dataclass
class ListSndsReportsResponse:
    """Paginated list of Microsoft SNDS reports."""

    snds_reports: List[SndsReport] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListSndsReportsResponse":
        """Create from API response data."""
        return cls(
            snds_reports=[
                SndsReport.from_dict(item) for item in data.get("snds_reports") or []
            ],
            next_cursor=data.get("next_cursor"),
        )


@dataclass
class ListSndsReportsParams:
    """Query parameters for listing Microsoft SNDS reports."""

    ip: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    cursor: Optional[str] = None
    limit: Optional[int] = None

    def to_query(self) -> QueryItems:
        """Build query string items."""
        return (
            _query_value("ip", self.ip)
            + _query_value("start_date", self.start_date)
            + _query_value("end_date", self.end_date)
            + _query_value("cursor", self.cursor)
            + _query_limit(self.limit)
        )


def _str(value: Any) -> str:
    return "" if value is None else str(value)


def _int(value: Any) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def _float(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _strs(value: Any) -> List[str]:
    return [str(item) for item in value] if isinstance(value, list) else []


def _dict(value: Any) -> Dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _dicts(value: Any) -> List[Dict[str, Any]]:
    return (
        [item for item in value if isinstance(item, dict)]
        if isinstance(value, list)
        else []
    )


def _unwrap(data: Dict[str, Any], key: str) -> Dict[str, Any]:
    inner = data.get(key)
    return inner if isinstance(inner, dict) else data


def _next_cursor(data: Dict[str, Any]) -> Optional[str]:
    cursor = data.get("next_cursor")
    if cursor is None and isinstance(data.get("pagination"), dict):
        cursor = data["pagination"].get("next_cursor")
    return cursor if isinstance(cursor, str) else None


def _page(cursor: Optional[str], limit: Optional[int]) -> QueryItems:
    return _query_value("cursor", cursor) + _query_limit(limit)


def _workspace_ids(ids: List[int]) -> QueryItems:
    return [("workspace_ids", str(workspace_id)) for workspace_id in ids]


def _set(result: Dict[str, Any], key: str, value: Any) -> None:
    if value is not None:
        result[key] = value


# --- Workspaces -------------------------------------------------------------


@dataclass
class Workspace:
    """A workspace of the organization."""

    workspace_id: int
    name: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Workspace":
        """Create from API response data."""
        return cls(
            workspace_id=_int(data.get("workspace_id")), name=_str(data.get("name"))
        )


@dataclass
class ListWorkspacesParams:
    """Query parameters for listing workspaces (limit: default 50, max 1000)."""

    cursor: Optional[str] = None
    limit: Optional[int] = None
    filter_name: Optional[str] = None

    def to_query(self) -> QueryItems:
        """Build query string items."""
        return _page(self.cursor, self.limit) + _query_value(
            "filter[name]", self.filter_name
        )


@dataclass
class ListWorkspacesResponse:
    """Paginated list of workspaces."""

    workspaces: List[Workspace] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListWorkspacesResponse":
        """Create from API response data."""
        return cls(
            workspaces=[
                Workspace.from_dict(item) for item in _dicts(data.get("workspaces"))
            ],
            next_cursor=_next_cursor(data),
        )


# --- Lanes and tracks -------------------------------------------------------


@dataclass
class RelayLane:
    """SMTP relay of a relay lane.

    use_tls True means TLS from the start of the connection (implicit TLS, usually
    port 465); False (the default) a plain connection upgraded with STARTTLS (usually
    port 587). The password is sent when creating a lane and never returned.
    """

    hostname: str
    username: str
    port: int
    use_tls: bool = False
    password: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RelayLane":
        """Create from API response data."""
        return cls(
            hostname=_str(data.get("hostname")),
            username=_str(data.get("username")),
            port=_int(data.get("port")),
            use_tls=data.get("use_tls") is True,
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to the create-lane request format."""
        result: Dict[str, Any] = {
            "hostname": self.hostname,
            "username": self.username,
            "password": self.password or "",
            "port": self.port,
        }
        if self.use_tls:
            result["use_tls"] = True
        return result


@dataclass
class Lane:
    """A sending path: a dedicated IP (``ip`` set) or an SMTP relay (``relay_lane``)."""

    lane_id: str
    title: str = ""
    organization_id: int = 0
    created_at: int = 0
    ip: Optional[str] = None
    relay_lane: Optional[RelayLane] = None

    @property
    def is_ip_lane(self) -> bool:
        """Whether this is an IP lane."""
        return self.relay_lane is None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Lane":
        """Create from API response data."""
        ip_lane = data.get("ip_lane")
        relay = data.get("relay_lane")
        return cls(
            lane_id=_str(data.get("lane_id")),
            title=_str(data.get("title")),
            organization_id=_int(data.get("organization_id")),
            created_at=_int(data.get("created_at")),
            ip=_str(ip_lane.get("ip")) if isinstance(ip_lane, dict) else None,
            relay_lane=RelayLane.from_dict(relay) if isinstance(relay, dict) else None,
        )


@dataclass
class ListLanesParams:
    """Query parameters for listing lanes (``lane_type``: ``ip`` or ``relay``; limit max 100)."""

    lane_type: Optional[str] = None
    cursor: Optional[str] = None
    limit: Optional[int] = None

    def to_query(self) -> QueryItems:
        """Build query string items."""
        return _query_value("type", self.lane_type) + _page(self.cursor, self.limit)


@dataclass
class ListLanesResponse:
    """Paginated list of lanes."""

    lanes: List[Lane] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListLanesResponse":
        """Create from API response data."""
        return cls(
            lanes=[Lane.from_dict(item) for item in _dicts(data.get("lanes"))],
            next_cursor=_next_cursor(data),
        )


@dataclass
class Track:
    """A group of lanes that email is sent through.

    hourly_limit is the most emails the track's IP lanes may send per hour.
    """

    track_id: str
    title: str = ""
    type: str = "email"
    tags: List[str] = field(default_factory=list)
    hourly_limit: int = 0
    created_at: int = 0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Track":
        """Create from API response data (with or without the ``track`` wrapper)."""
        payload = _unwrap(data, "track")
        return cls(
            track_id=_str(payload.get("track_id")),
            title=_str(payload.get("title")),
            type=_str(payload.get("type")) or "email",
            tags=_strs(payload.get("tags")),
            hourly_limit=_int(payload.get("hourly_limit")),
            created_at=_int(payload.get("created_at")),
        )


@dataclass
class CreateTrackRequest:
    """Request body for creating a track."""

    title: str
    tags: Optional[List[str]] = None
    lane_ids: Optional[List[str]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to API request format."""
        result: Dict[str, Any] = {"title": self.title}
        _set(result, "tags", self.tags)
        _set(result, "lane_ids", self.lane_ids)
        return result


@dataclass
class UpdateTrackRequest:
    """Changes to a track. None leaves a field unchanged; ``tags`` replaces the tags."""

    title: Optional[str] = None
    add_lane_ids: Optional[List[str]] = None
    remove_lane_ids: Optional[List[str]] = None
    tags: Optional[List[str]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to API request format."""
        result: Dict[str, Any] = {}
        _set(result, "title", self.title)
        _set(result, "add_lane_ids", self.add_lane_ids)
        _set(result, "remove_lane_ids", self.remove_lane_ids)
        _set(result, "tags", self.tags)
        return result


@dataclass
class ListTracksResponse:
    """Paginated list of tracks."""

    tracks: List[Track] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListTracksResponse":
        """Create from API response data."""
        return cls(
            tracks=[Track.from_dict(item) for item in _dicts(data.get("tracks"))],
            next_cursor=_next_cursor(data),
        )


# --- Email usage and stats --------------------------------------------------


@dataclass
class TimeSeriesParams:
    """Filters for get_email_usage and get_email_stats.

    By default all workspaces are counted from the first day of the current UTC month
    through today, per day. Dates are YYYY-MM-DD; ``granularity`` is ``day`` or
    ``month``. The range can span at most 90 days per day and 365 days per month, and
    workspace_ids accepts at most 100 IDs.
    """

    workspace_ids: List[int] = field(default_factory=list)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    granularity: Optional[str] = None

    def to_query(self) -> QueryItems:
        """Build query string items (repeated workspace_ids keys)."""
        return (
            _workspace_ids(self.workspace_ids)
            + _query_value("start_date", self.start_date)
            + _query_value("end_date", self.end_date)
            + _query_value("granularity", self.granularity)
        )


@dataclass
class EmailUsageEntry:
    """Emails sent in one day or month (clipped to the requested range)."""

    start_date: str
    end_date: str
    sent: int


@dataclass
class EmailUsage:
    """Emails the organization sent over a range; ``usage`` is oldest first."""

    start_date: str
    end_date: str
    granularity: str
    total_sent: int
    usage: List[EmailUsageEntry] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EmailUsage":
        """Create from API response data."""
        total = _dict(data.get("total"))
        return cls(
            start_date=_str(data.get("start_date")),
            end_date=_str(data.get("end_date")),
            granularity=_str(data.get("granularity")),
            total_sent=_int(total.get("sent")),
            usage=[
                EmailUsageEntry(
                    start_date=_str(item.get("start_date")),
                    end_date=_str(item.get("end_date")),
                    sent=_int(item.get("sent")),
                )
                for item in _dicts(data.get("usage"))
            ],
        )


_STATS_FIELDS = (
    "sent",
    "delivered",
    "hard_bounces",
    "soft_bounces",
    "drops",
    "spam_complaints",
    "unsubscribes",
    "opens",
    "clicks",
)


@dataclass
class EmailStatsCounts:
    """Email event counts. Events are counted on the UTC day they happened, so
    ``delivered`` can exceed ``sent``. ``start_date``/``end_date`` are empty on totals.
    """

    sent: int = 0
    delivered: int = 0
    hard_bounces: int = 0
    soft_bounces: int = 0
    drops: int = 0
    spam_complaints: int = 0
    unsubscribes: int = 0
    opens: int = 0
    clicks: int = 0
    start_date: str = ""
    end_date: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EmailStatsCounts":
        """Create from API response data."""
        counts = {name: _int(data.get(name)) for name in _STATS_FIELDS}
        return cls(
            start_date=_str(data.get("start_date")),
            end_date=_str(data.get("end_date")),
            **counts,
        )


@dataclass
class EmailStats:
    """Email events over a range; ``stats`` is oldest first."""

    start_date: str
    end_date: str
    granularity: str
    total: EmailStatsCounts
    stats: List[EmailStatsCounts] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EmailStats":
        """Create from API response data."""
        total = _dict(data.get("total"))
        return cls(
            start_date=_str(data.get("start_date")),
            end_date=_str(data.get("end_date")),
            granularity=_str(data.get("granularity")),
            total=EmailStatsCounts.from_dict(total),
            stats=[
                EmailStatsCounts.from_dict(item) for item in _dicts(data.get("stats"))
            ],
        )


# --- Webhook configurations -------------------------------------------------


@dataclass
class WebhookConfig:
    """A webhook endpoint of a workspace (managed with the Organization API).

    ``transformation_type`` is ``laneful``, ``mailgun`` or ``sendgrid``; an empty
    ``event_types`` subscribes to all events.
    """

    webhook_id: int
    workspace_id: int
    webhook_url: str
    event_types: List[str] = field(default_factory=list)
    batch_mode: bool = False
    transformation_type: str = "laneful"
    created_at: int = 0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WebhookConfig":
        """Create from API response data (with or without the ``webhook`` wrapper)."""
        payload = _unwrap(data, "webhook")
        return cls(
            webhook_id=_int(payload.get("webhook_id")),
            workspace_id=_int(payload.get("workspace_id")),
            webhook_url=_str(payload.get("webhook_url")),
            event_types=_strs(payload.get("event_types")),
            batch_mode=payload.get("batch_mode") is True,
            transformation_type=_str(payload.get("transformation_type")) or "laneful",
            created_at=_int(payload.get("created_at")),
        )


@dataclass
class WebhookConfigRequest:
    """Creates or replaces a webhook.

    ``webhook_url`` must use https:// and be publicly reachable. ``event_types`` may
    hold request, delivery, open, click, drop, spam_complaint, unsubscribe and bounce
    (empty subscribes to all). update_webhook replaces the whole configuration:
    omitted ``batch_mode`` and ``transformation_type`` reset to False and ``laneful``.
    """

    webhook_url: str
    event_types: List[str] = field(default_factory=list)
    batch_mode: Optional[bool] = None
    transformation_type: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to API request format."""
        result: Dict[str, Any] = {
            "webhook_url": self.webhook_url,
            "event_types": list(self.event_types),
        }
        _set(result, "batch_mode", self.batch_mode)
        _set(result, "transformation_type", self.transformation_type)
        return result


@dataclass
class CreateWebhookResponse:
    """A new webhook and its signing secret (only returned here and by get_webhook_secret)."""

    webhook: WebhookConfig
    signing_secret: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CreateWebhookResponse":
        """Create from API response data."""
        webhook = _dict(data.get("webhook"))
        return cls(
            webhook=WebhookConfig.from_dict(webhook),
            signing_secret=_str(data.get("signing_secret")),
        )


# --- Bounces, unsubscribes and API keys -------------------------------------


@dataclass
class Bounce:
    """A bounce or spam complaint recorded for an address.

    ``code`` is the SMTP code or ``spam-complaint``. Only hard bounces (``is_hard``)
    suppress sends. ``deliverability_issue`` is True when the sending side (reputation,
    authentication or content) caused the bounce.
    """

    email: str
    code: str = ""
    extended_code: str = ""
    text: str = ""
    is_hard: bool = False
    deliverability_issue: bool = False
    created_at: int = 0
    profile_id: Optional[int] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Bounce":
        """Create from API response data."""
        profile_id = data.get("profile_id")
        return cls(
            email=_str(data.get("email")),
            code=_str(data.get("code")),
            extended_code=_str(data.get("extended_code")),
            text=_str(data.get("text")),
            is_hard=data.get("is_hard") is True,
            deliverability_issue=data.get("deliverability_issue") is True,
            created_at=_int(data.get("created_at")),
            profile_id=profile_id if isinstance(profile_id, int) else None,
        )


@dataclass
class ListBouncesParams:
    """Query parameters for listing bounces (limit: default 50, max 1000)."""

    cursor: Optional[str] = None
    limit: Optional[int] = None
    email: Optional[str] = None

    def to_query(self) -> QueryItems:
        """Build query string items."""
        return _page(self.cursor, self.limit) + _query_value("email", self.email)


@dataclass
class ListBouncesResponse:
    """Paginated list of bounces."""

    bounces: List[Bounce] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListBouncesResponse":
        """Create from API response data."""
        return cls(
            bounces=[Bounce.from_dict(item) for item in _dicts(data.get("bounces"))],
            next_cursor=_next_cursor(data),
        )


@dataclass
class Unsubscribe:
    """An unsubscribed address and the groups it unsubscribed from."""

    email: str
    unsubscribe_groups: List[UnsubscribeGroup] = field(default_factory=list)
    created_at: int = 0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Unsubscribe":
        """Create from API response data."""
        return cls(
            email=_str(data.get("email")),
            unsubscribe_groups=[
                UnsubscribeGroup.from_dict(item)
                for item in _dicts(data.get("unsubscribe_groups"))
            ],
            created_at=_int(data.get("created_at")),
        )


@dataclass
class ListUnsubscribesParams:
    """Query parameters for listing unsubscribes (limit: default 50, max 1000)."""

    cursor: Optional[str] = None
    limit: Optional[int] = None
    unsubscribe_group_id: Optional[int] = None

    def to_query(self) -> QueryItems:
        """Build query string items."""
        return _page(self.cursor, self.limit) + _query_value(
            "unsubscribe_group_id", self.unsubscribe_group_id
        )


@dataclass
class ListUnsubscribesResponse:
    """Paginated list of unsubscribes."""

    unsubscribes: List[Unsubscribe] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListUnsubscribesResponse":
        """Create from API response data."""
        return cls(
            unsubscribes=[
                Unsubscribe.from_dict(item) for item in _dicts(data.get("unsubscribes"))
            ],
            next_cursor=_next_cursor(data),
        )


@dataclass
class ApiKey:
    """A workspace API key, used to send email for that workspace.

    Email sent with the key goes through ``track_id`` (a domain's email_track_id
    overrides it). ``allowed_ips`` lists IPv4 addresses or CIDR ranges allowed to use
    the key; empty means any IP. ``key`` is the secret, returned only by create_api_key.
    """

    api_key_id: str
    workspace_id: int = 0
    name: str = ""
    track_id: str = ""
    allowed_ips: List[str] = field(default_factory=list)
    created_at: int = 0
    key: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ApiKey":
        """Create from API response data (with or without the ``api_key`` wrapper)."""
        payload = _unwrap(data, "api_key")
        key = payload.get("key")
        return cls(
            api_key_id=_str(payload.get("api_key_id")),
            workspace_id=_int(payload.get("workspace_id")),
            name=_str(payload.get("name")),
            track_id=_str(payload.get("track_id")),
            allowed_ips=_strs(payload.get("allowed_ips")),
            created_at=_int(payload.get("created_at")),
            key=key if isinstance(key, str) else None,
        )


@dataclass
class ApiKeyRequest:
    """Creates an API key (name and track_id required) or changes one.

    On update, None leaves a field unchanged and an empty ``allowed_ips`` allows any IP.
    """

    name: Optional[str] = None
    track_id: Optional[str] = None
    allowed_ips: Optional[List[str]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to API request format."""
        result: Dict[str, Any] = {}
        _set(result, "name", self.name)
        _set(result, "track_id", self.track_id)
        _set(result, "allowed_ips", self.allowed_ips)
        return result


# --- More analytics ---------------------------------------------------------


@dataclass
class DomainFleetReason:
    """Evidence behind a domain's health bands.

    ``source`` is outlook_snds, postmaster_spam, event_spam, soft_bounce_warning,
    bounce_critical, hard_bounce, dmarc_auth or dmarc_policy; ``band`` is critical,
    watch, healthy or nodata.
    """

    source: str
    band: str
    day: str
    value: str
    detail: str = ""
    metric: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DomainFleetReason":
        """Create from API response data."""
        metric = data.get("metric")
        return cls(
            source=_str(data.get("source")),
            band=_str(data.get("band")),
            day=_str(data.get("day")),
            value=_str(data.get("value")),
            detail=_str(data.get("detail")),
            metric=metric if isinstance(metric, str) else None,
        )


@dataclass
class DomainFleetEntry:
    """Deliverability health of one sending domain over the radar's window.

    ``health`` is the worst band reached; ``daily_bands`` has one band per day, oldest
    first. ``workspace_id`` is None when the domain isn't in a workspace;
    ``first_in_band_at`` is None when healthy or nodata. ``low_volume`` means fewer
    than 100 messages per day, so the bands rest on thin data.
    """

    domain: str
    workspace_id: Optional[int]
    volume: int
    health: str
    daily_bands: List[str] = field(default_factory=list)
    reasons: List[DomainFleetReason] = field(default_factory=list)
    low_volume: bool = False
    first_in_band_at: Optional[str] = None
    computed_at: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DomainFleetEntry":
        """Create from API response data."""
        workspace_id = data.get("workspace_id")
        first = data.get("first_in_band_at")
        return cls(
            domain=_str(data.get("domain")),
            workspace_id=workspace_id if isinstance(workspace_id, int) else None,
            volume=_int(data.get("volume")),
            health=_str(data.get("health")),
            daily_bands=_strs(data.get("daily_bands")),
            reasons=[
                DomainFleetReason.from_dict(r) for r in _dicts(data.get("reasons"))
            ],
            low_volume=data.get("low_volume") is True,
            first_in_band_at=first if isinstance(first, str) else None,
            computed_at=_str(data.get("computed_at")),
        )


@dataclass
class ListDomainFleetRadarParams:
    """Query parameters for the domain fleet radar (days: default 3, max 7)."""

    days: Optional[int] = None
    cursor: Optional[str] = None
    limit: Optional[int] = None

    def to_query(self) -> QueryItems:
        """Build query string items."""
        return _query_value("days", self.days) + _page(self.cursor, self.limit)


@dataclass
class ListDomainFleetRadarResponse:
    """Paginated domain fleet radar, worst band first, then highest volume first."""

    domains: List[DomainFleetEntry] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListDomainFleetRadarResponse":
        """Create from API response data."""
        return cls(
            domains=[
                DomainFleetEntry.from_dict(item) for item in _dicts(data.get("domains"))
            ],
            next_cursor=_next_cursor(data),
        )


@dataclass
class TrackQueueDepth:
    """Mail of one track queued for delivery; ``isp`` is keyed by mailbox provider."""

    total: int
    isp: Dict[str, int] = field(default_factory=dict)


@dataclass
class QueueDepth:
    """Mail currently queued for delivery, keyed by track ID.

    ``enabled`` is False when queue depth isn't enabled (enterprise only); ``complete``
    is False when the counts are a lower bound.
    """

    enabled: bool
    complete: bool
    tracks: Dict[str, TrackQueueDepth] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "QueueDepth":
        """Create from API response data."""
        tracks_data = _dict(data.get("tracks"))
        tracks: Dict[str, TrackQueueDepth] = {}
        for track_id, value in tracks_data.items():
            if not isinstance(value, dict):
                continue
            isp = _dict(value.get("isp"))
            tracks[track_id] = TrackQueueDepth(
                total=_int(value.get("total")),
                isp={provider: _int(count) for provider, count in isp.items()},
            )
        return cls(
            enabled=data.get("enabled") is True,
            complete=data.get("complete") is True,
            tracks=tracks,
        )


@dataclass
class GooglePostmasterParams:
    """Query parameters for Google Postmaster domain stats and compliance reports.

    ``latest_only`` (compliance reports only) returns each domain's reports on its
    latest date, its current state.
    """

    workspace_ids: List[int] = field(default_factory=list)
    domain: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    cursor: Optional[str] = None
    limit: Optional[int] = None
    latest_only: bool = False

    def to_query(self) -> QueryItems:
        """Build query string items (repeated workspace_ids keys)."""
        items = (
            _workspace_ids(self.workspace_ids)
            + _query_value("domain", self.domain)
            + _query_value("start_date", self.start_date)
            + _query_value("end_date", self.end_date)
            + _page(self.cursor, self.limit)
        )
        if self.latest_only:
            items.append(("latest_only", "true"))
        return items


_DOMAIN_STATS_RATES = (
    "spam_rate",
    "delivery_error_rate",
    "reject_low_ip_reputation_rate",
    "reject_low_domain_reputation_rate",
    "reject_ip_in_rbls_rate",
    "reject_spammy_content_rate",
    "reject_bad_ptr_record_rate",
    "reject_bad_attachment_rate",
    "reject_stamp_policy_rate",
    "reject_other_rate",
    "temp_fail_anomalous_traffic_rate",
    "temp_fail_other_rate",
    "spf_success_rate",
    "dkim_success_rate",
    "dmarc_success_rate",
    "tls_outbound_rate",
)


@dataclass
class GooglePostmasterDomainStats:
    """Daily Google Postmaster Tools stats for a domain. Rates are percentages."""

    workspace_id: int
    domain: str
    date: str
    spam_rate: float = 0.0
    delivery_error_rate: float = 0.0
    reject_low_ip_reputation_rate: float = 0.0
    reject_low_domain_reputation_rate: float = 0.0
    reject_ip_in_rbls_rate: float = 0.0
    reject_spammy_content_rate: float = 0.0
    reject_bad_ptr_record_rate: float = 0.0
    reject_bad_attachment_rate: float = 0.0
    reject_stamp_policy_rate: float = 0.0
    reject_other_rate: float = 0.0
    temp_fail_anomalous_traffic_rate: float = 0.0
    temp_fail_other_rate: float = 0.0
    spf_success_rate: float = 0.0
    dkim_success_rate: float = 0.0
    dmarc_success_rate: float = 0.0
    tls_outbound_rate: float = 0.0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GooglePostmasterDomainStats":
        """Create from API response data."""
        rates = {name: _float(data.get(name)) for name in _DOMAIN_STATS_RATES}
        return cls(
            workspace_id=_int(data.get("workspace_id")),
            domain=_str(data.get("domain")),
            date=_str(data.get("date")),
            **rates,
        )


@dataclass
class ListGooglePostmasterDomainStatsResponse:
    """Paginated list of Google Postmaster domain stats."""

    domain_stats: List[GooglePostmasterDomainStats] = field(default_factory=list)
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(
        cls, data: Dict[str, Any]
    ) -> "ListGooglePostmasterDomainStatsResponse":
        """Create from API response data."""
        return cls(
            domain_stats=[
                GooglePostmasterDomainStats.from_dict(item)
                for item in _dicts(data.get("domain_stats"))
            ],
            next_cursor=_next_cursor(data),
        )


@dataclass
class GooglePostmasterComplianceReport:
    """Google's verdict on one Gmail bulk-sender requirement for a domain.

    ``requirement`` and ``status`` are as named by Google (e.g. DMARC_POLICY,
    COMPLIANT); the overall verdict is the DELIVERABILITY_STATUS requirement.
    """

    workspace_id: int
    domain: str
    date: str
    requirement: str
    status: str
    reason: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GooglePostmasterComplianceReport":
        """Create from API response data."""
        return cls(
            workspace_id=_int(data.get("workspace_id")),
            domain=_str(data.get("domain")),
            date=_str(data.get("date")),
            requirement=_str(data.get("requirement")),
            status=_str(data.get("status")),
            reason=_str(data.get("reason")),
        )


@dataclass
class ListGooglePostmasterComplianceReportsResponse:
    """Paginated list of Google Postmaster compliance reports."""

    compliance_reports: List[GooglePostmasterComplianceReport] = field(
        default_factory=list
    )
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(
        cls, data: Dict[str, Any]
    ) -> "ListGooglePostmasterComplianceReportsResponse":
        """Create from API response data."""
        return cls(
            compliance_reports=[
                GooglePostmasterComplianceReport.from_dict(item)
                for item in _dicts(data.get("compliance_reports"))
            ],
            next_cursor=_next_cursor(data),
        )
