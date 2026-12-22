# Closed, allowlisted response views for the flagged configuration reads.
#
# Row CONN-ADGUARD-HOME-AGENT-R007: every read tool returning configuration
# or credential-capable data has a closed named output model, built by
# picking an ALLOWLIST of fields from the upstream response, so a new
# upstream field cannot leak through a denylist. The kept fields' wire
# values are the upstream values unchanged.
#
# The upstream shapes are the connector's own control API contract:
# GET /control/querylog/config returns enabled, interval,
# anonymize_client_ip, ignored and ignored_enabled; GET /control/stats/config
# returns enabled, interval, ignored and ignored_enabled; the two Apple
# profile endpoints serve a free-form profile document, which the client
# carries as a status/content_type/text envelope (the profile payload itself
# has no fixed schema, which is why those two tools are destructive).

from typing import Any

from pydantic import BaseModel, Field


def _pick(source: Any, name: str, default: Any) -> Any:
    """One allowlisted field of the upstream payload; others never enter."""
    if not isinstance(source, dict):
        return default
    value = source.get(name)
    return default if value is None else value


def _pick_list(source: Any, name: str) -> list[str]:
    """One allowlisted list field; a non-list upstream value yields []."""
    value = _pick(source, name, [])
    if not isinstance(value, list):
        return []
    return [str(item) for item in value]


class QueryLogConfigView(BaseModel):
    """The query log configuration, closed to the five allowlisted fields."""

    enabled: bool = False
    interval: int = 0
    anonymize_client_ip: bool = False
    ignored: list[str] = Field(default_factory=list)
    ignored_enabled: bool = False

    @classmethod
    def from_upstream(cls, payload: Any) -> "QueryLogConfigView":
        """Pick the allowlisted fields; every other upstream field drops."""
        return cls(
            enabled=_pick(payload, "enabled", False),
            interval=_pick(payload, "interval", 0),
            anonymize_client_ip=_pick(payload, "anonymize_client_ip", False),
            ignored=_pick_list(payload, "ignored"),
            ignored_enabled=_pick(payload, "ignored_enabled", False),
        )


class StatsConfigView(BaseModel):
    """The statistics configuration, closed to the four allowlisted fields."""

    enabled: bool = False
    interval: int = 0
    ignored: list[str] = Field(default_factory=list)
    ignored_enabled: bool = False

    @classmethod
    def from_upstream(cls, payload: Any) -> "StatsConfigView":
        """Pick the allowlisted fields; every other upstream field drops."""
        return cls(
            enabled=_pick(payload, "enabled", False),
            interval=_pick(payload, "interval", 0),
            ignored=_pick_list(payload, "ignored"),
            ignored_enabled=_pick(payload, "ignored_enabled", False),
        )


class AppleProfileReceipt(BaseModel):
    """The receipt of an Apple profile download, closed to three fields.

    The endpoint serves a free-form profile document, not a fixed schema;
    the receipt keeps the envelope the client builds for it and nothing
    else, so a new field upstream cannot leak through.
    """

    status: str = ""
    content_type: str = ""
    text: str = ""

    @classmethod
    def from_upstream(cls, payload: Any) -> "AppleProfileReceipt":
        """Pick the allowlisted envelope fields; every other field drops."""
        return cls(
            status=_pick(payload, "status", ""),
            content_type=_pick(payload, "content_type", ""),
            text=_pick(payload, "text", ""),
        )


class TlsView(BaseModel):
    """The TLS configuration and its validation result, without key material.

    The upstream object also has the certificate chain and the private key
    fields; none of them is in the allowlist.
    """

    enabled: bool | None = None
    server_name: str | None = None
    force_https: bool | None = None
    port_https: int | None = None
    port_dns_over_tls: int | None = None
    port_dns_over_quic: int | None = None
    port_dnscrypt: int | None = None
    serve_plain_dns: bool | None = None
    certificate_path: str | None = None
    valid_cert: bool | None = None
    valid_chain: bool | None = None
    valid_pair: bool | None = None
    subject: str | None = None
    issuer: str | None = None
    not_before: str | None = None
    not_after: str | None = None
    dns_names: list[str] | None = None
    warning_validation: str | None = None

    @classmethod
    def from_upstream(cls, payload: Any) -> "TlsView":
        """Pick the allowlisted fields; every other upstream field drops."""
        return cls(**{name: _pick(payload, name, None) for name in cls.model_fields})


class RewriteView(BaseModel):
    """One DNS rewrite."""

    domain: str
    answer: str
    enabled: bool | None = None


class RewriteListView(BaseModel):
    """The DNS rewrites and their number."""

    result: list[RewriteView]
    count: int

    @classmethod
    def from_upstream(cls, payload: Any) -> "RewriteListView":
        """Read the upstream list; any other reply is refused."""
        if not isinstance(payload, list):
            raise ValueError("the server did not return a list of rewrites")
        rewrites = [RewriteView.model_validate(item) for item in payload]
        return cls(result=rewrites, count=len(rewrites))
