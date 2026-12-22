#!/usr/bin/env python


from importlib.metadata import version as _v
from typing import Any

import httpx
from scion_sdk.httpsupport.api_client import BaseApiClient
from scion_sdk.httpsupport.auth import BasicAuth
from scion_sdk.mcp.destructive import destructive_operation

from adguard_home_agent.closed_views import (
    AppleProfileReceipt,
    QueryLogConfigView,
    StatsConfigView,
    TlsView,
)

__version__ = _v("adguard-home-agent")


#: Settings prefix of the runtime TLS profile (``ADGUARD_TLS_PROFILE``,
#: ``ADGUARD_CA_BUNDLE_REF``, ...). Verification cannot be disabled.
TLS_SERVICE = "ADGUARD"


#: The settings of one persistent client, by the name the server uses.
_CLIENT_FIELDS = frozenset(
    {
        "use_global_settings",
        "filtering_enabled",
        "parental_enabled",
        "safebrowsing_enabled",
        "safe_search",
        "use_global_blocked_services",
        "blocked_services_schedule",
        "blocked_services",
        "upstreams",
        "tags",
        "ignore_querylog",
        "ignore_statistics",
        "upstreams_cache_enabled",
        "upstreams_cache_size",
    }
)


class Api(BaseApiClient):
    """AdGuard Home control API on the SDK governed HTTP client."""

    def __init__(
        self,
        base_url: str,
        username: str | None = None,
        password: str | None = None,
        transport: httpx.BaseTransport | None = None,
    ):
        auth = BasicAuth(username, password) if username and password else None
        super().__init__(
            base_url,
            auth=auth,
            headers={"Content-Type": "application/json"},
            tls_service=TLS_SERVICE,
            transport=transport,
        )
        self.username = username
        self.password = password

    def request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        data: Any | None = None,
    ) -> Any:
        """Make a request to the AdGuard Home API."""
        response = self._send(method, endpoint, params=params, json=data)
        if response.status_code >= 400:
            raise self._map_error(response, self._parse_body(response))
        if response.status_code == 204:
            return {"status": "success"}
        if not response.text.strip():
            return {"status": "success", "message": "Empty response"}
        try:
            return response.json()
        except ValueError:
            return {
                "status": "success",
                "content_type": response.headers.get("Content-Type", "unknown"),
                "text": response.text,
            }

    # Row CONN-ADGUARD-HOME-AGENT-R007: the verb shortcuts are redeclared on
    # the client class so every declaration sits on this connector's own
    # methods and the SDK mixin is never mutated. The effects table sets their
    # verbs and applies the destructive declaration at import time. get and
    # head reach every read endpoint, including the session end and the
    # value-bearing profile documents, so they are declared destructive and
    # served by hand behind the confirmation gate.
    def get(self, endpoint: str, **kwargs: Any) -> dict[str, Any]:
        """Send a GET request to one endpoint."""
        return super().get(endpoint, **kwargs)

    def head(self, endpoint: str, **kwargs: Any) -> dict[str, Any]:
        """Send a HEAD request to one endpoint."""
        return super().head(endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs: Any) -> dict[str, Any]:
        """Send a POST request to one endpoint."""
        return super().post(endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs: Any) -> dict[str, Any]:
        """Send a PUT request to one endpoint."""
        return super().put(endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs: Any) -> dict[str, Any]:
        """Send a PATCH request to one endpoint."""
        return super().patch(endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs: Any) -> dict[str, Any]:
        """Send a DELETE request to one endpoint."""
        return super().delete(endpoint, **kwargs)

    # Row CONN-ADGUARD-HOME-AGENT-R008: these endpoints replace the stored
    # object, so an operation that names only some fields reads the stored
    # object first and sends it back with the named fields changed.
    def _stored(self, endpoint: str) -> dict[str, Any]:
        """The stored object of one endpoint; refuses a reply that is none."""
        stored = self.request("GET", endpoint)
        if not isinstance(stored, dict):
            raise ValueError(f"{endpoint} did not return the stored settings")
        return stored

    def _merged(
        self, endpoint: str, fields: tuple[str, ...], changes: dict[str, Any]
    ) -> dict[str, Any]:
        """The stored ``fields`` of one endpoint with the given changes applied."""
        stored = self._stored(endpoint)
        merged = {name: stored[name] for name in fields if name in stored}
        if not merged:
            raise ValueError(f"{endpoint} did not return the stored settings")
        merged.update({k: v for k, v in changes.items() if v is not None})
        return merged

    def get_version(self) -> dict[str, Any]:
        """Get AdGuard Home status/version."""
        return self.request("GET", "/control/status")

    def get_stats(self) -> dict[str, Any]:
        """Get overall statistics."""
        return self.request("GET", "/control/stats")

    def get_dns_info(self) -> dict[str, Any]:
        """Get general DNS parameters."""
        return self.request("GET", "/control/dns_info")

    def set_dns_config(self, config: dict[str, Any]) -> dict[str, Any]:
        """Set general DNS parameters."""
        return self.request("POST", "/control/dns_config", data=config)

    def set_protection(
        self, enabled: bool, duration: int | None = None
    ) -> dict[str, Any]:
        """Set protection state and duration."""
        data: dict[str, Any] = {"enabled": enabled}
        if duration is not None:
            data["duration"] = duration
        return self.request("POST", "/control/protection", data=data)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write (it clears the DNS cache), so
    # it carries the explicit destructive declaration and its hand-registered
    # tool is served destructive behind the confirmation gate.
    @destructive_operation
    def _clear_cache(self) -> dict[str, Any]:
        """Clear DNS cache."""
        return self.request("POST", "/control/cache_clear")

    # Row CONN-ADGUARD-HOME-AGENT-R010: a POST; private, served by hand behind
    # the confirmation gate.
    @destructive_operation
    def _test_upstream_dns(
        self,
        upstreams: list[str],
        bootstrap_dns: list[str] | None = None,
        fallback_dns: list[str] | None = None,
        private_upstream: list[str] | None = None,
    ) -> dict[str, Any]:
        """Test upstream configuration."""
        data: dict[str, Any] = {
            "upstream_dns": upstreams,
            "bootstrap_dns": bootstrap_dns or [],
        }
        if fallback_dns is not None:
            data["fallback_dns"] = fallback_dns
        if private_upstream is not None:
            data["private_upstream"] = private_upstream
        return self.request("POST", "/control/test_upstream_dns", data=data)

    def list_clients(self) -> dict[str, Any]:
        """List clients."""
        return self.request("GET", "/control/clients")

    def add_client(self, name: str, ids: list[str], **kwargs: Any) -> dict[str, Any]:
        """Add a new client.

        Args:
            name: Client name
            ids: List of IP, CIDR, MAC, or ClientIDs
            kwargs: Other client settings, by the name the server uses
                (use_global_settings, filtering_enabled, parental_enabled,
                safebrowsing_enabled, safe_search, blocked_services, tags,
                upstreams, ...). An unknown name is refused.
        """
        unknown = set(kwargs) - _CLIENT_FIELDS
        if unknown:
            raise TypeError(f"unknown client settings: {sorted(unknown)}")
        data = {
            "name": name,
            "ids": ids,
            "use_global_settings": True,
            "use_global_blocked_services": "blocked_services" not in kwargs,
            "filtering_enabled": True,
            "parental_enabled": False,
            "safebrowsing_enabled": False,
            "tags": [],
            "upstreams": [],
            **kwargs,
        }
        return self.request("POST", "/control/clients/add", data=data)

    def update_client(self, name: str, data: dict[str, Any]) -> dict[str, Any]:
        """Change settings of a client; a setting that is not named is kept."""
        unknown = set(data) - _CLIENT_FIELDS - {"name", "ids"}
        if unknown or not data:
            raise ValueError(
                f"name known client settings to change, not {sorted(unknown)}"
            )
        clients = self._stored("/control/clients").get("clients") or []
        stored = next((c for c in clients if c.get("name") == name), None)
        if stored is None:
            raise ValueError(f"no persistent client is named {name!r}")
        merged = dict(stored)
        for field, value in data.items():
            kept = stored.get(field)
            if isinstance(value, dict) and isinstance(kept, dict):
                value = {**kept, **value}
            merged[field] = value
        return self.request(
            "POST", "/control/clients/update", data={"name": name, "data": merged}
        )

    def delete_client(self, name: str) -> dict[str, Any]:
        """Delete a client."""
        return self.request("POST", "/control/clients/delete", data={"name": name})

    def get_filtering_status(self) -> dict[str, Any]:
        """Get filtering status."""
        return self.request("GET", "/control/filtering/status")

    def set_filtering_config(self, enabled: bool, interval: int) -> dict[str, Any]:
        """Set filtering configuration."""
        return self.request(
            "POST",
            "/control/filtering/config",
            data={"enabled": enabled, "interval": interval},
        )

    def add_filter_url(
        self, name: str, url: str, whitelist: bool = False
    ) -> dict[str, Any]:
        """Add a filter URL."""
        return self.request(
            "POST",
            "/control/filtering/add_url",
            data={"name": name, "url": url, "whitelist": whitelist},
        )

    def remove_filter_url(self, url: str, whitelist: bool = False) -> dict[str, Any]:
        """Remove a filter URL."""
        return self.request(
            "POST",
            "/control/filtering/remove_url",
            data={"url": url, "whitelist": whitelist},
        )

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write (it refreshes every filter
    # list), so it carries the explicit destructive declaration and its
    # hand-registered tool is served destructive behind the confirmation gate.
    @destructive_operation
    def _refresh_filters(self, whitelist: bool = False) -> dict[str, Any]:
        """Refresh all filters."""
        return self.request(
            "POST", "/control/filtering/refresh", data={"whitelist": whitelist}
        )

    def get_all_blocked_services(self) -> dict[str, Any]:
        """Get available services to use for blocking."""
        return self.request("GET", "/control/blocked_services/all")

    def get_blocked_services_list(self) -> dict[str, Any]:
        """Get the blocked service ids and the schedule that pauses them."""
        return self.request("GET", "/control/blocked_services/get")

    def update_blocked_services(self, services: list[str]) -> dict[str, Any]:
        """Replace the blocked service ids; the stored schedule is kept."""
        return self.request(
            "PUT",
            "/control/blocked_services/update",
            data={
                **self._merged("/control/blocked_services/get", ("schedule",), {}),
                "ids": services,
            },
        )

    def set_filtering_rules(self, rules: list[str]) -> dict[str, Any]:
        """Set user-defined filter rules."""
        return self.request(
            "POST", "/control/filtering/set_rules", data={"rules": rules}
        )

    def check_host_filtering(self, name: str) -> dict[str, Any]:
        """Check if host name is filtered."""
        return self.request(
            "GET", "/control/filtering/check_host", params={"name": name}
        )

    def set_filter_url_params(
        self,
        url: str,
        name: str,
        whitelist: bool,
        enabled: bool | None = None,
        new_url: str | None = None,
    ) -> dict[str, Any]:
        """Set the name, address or state of one filter list.

        ``url`` names the stored list. ``enabled`` and ``new_url`` keep their
        stored value when they are not given.
        """
        if enabled is None:
            lists = self._stored("/control/filtering/status").get(
                "whitelist_filters" if whitelist else "filters"
            )
            stored = next((f for f in lists or [] if f.get("url") == url), None)
            if stored is None:
                raise ValueError(f"no filter list has the address {url!r}")
            enabled = bool(stored.get("enabled"))
        data = {
            "url": url,
            "whitelist": whitelist,
            "data": {"name": name, "url": new_url or url, "enabled": enabled},
        }
        return self.request("POST", "/control/filtering/set_url", data=data)

    def get_parental_status(self) -> dict[str, Any]:
        """Get parental control status."""
        return self.request("GET", "/control/parental/status")

    def enable_parental_control(self) -> dict[str, Any]:
        """Enable parental control."""
        return self.request("POST", "/control/parental/enable")

    def disable_parental_control(self) -> dict[str, Any]:
        """Disable parental control."""
        return self.request("POST", "/control/parental/disable")

    def get_safebrowsing_status(self) -> dict[str, Any]:
        """Get safe browsing status."""
        return self.request("GET", "/control/safebrowsing/status")

    def enable_safebrowsing(self) -> dict[str, Any]:
        """Enable safe browsing."""
        return self.request("POST", "/control/safebrowsing/enable")

    def disable_safebrowsing(self) -> dict[str, Any]:
        """Disable safe browsing."""
        return self.request("POST", "/control/safebrowsing/disable")

    def get_safesearch_status(self) -> dict[str, Any]:
        """Get safe search status."""
        return self.request("GET", "/control/safesearch/status")

    def update_safesearch_settings(
        self,
        enabled: bool,
        bing: bool | None = None,
        duckduckgo: bool | None = None,
        google: bool | None = None,
        pixabay: bool | None = None,
        yandex: bool | None = None,
        youtube: bool | None = None,
        ecosia: bool | None = None,
    ) -> dict[str, Any]:
        """Update safe search settings; an engine that is not named is kept."""
        changes = {
            "enabled": enabled,
            "bing": bing,
            "duckduckgo": duckduckgo,
            "google": google,
            "pixabay": pixabay,
            "yandex": yandex,
            "youtube": youtube,
            "ecosia": ecosia,
        }
        data = self._merged("/control/safesearch/status", tuple(changes), changes)
        return self.request("PUT", "/control/safesearch/settings", data=data)

    def get_query_log(
        self,
        limit: int = 20,
        older_than: str = "",
        response_status: str = "",
        search: str = "",
        reason: list[str] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Get the query log.

        Filter by ``reason`` (for example ``FilteredBlackList``) on a current
        server. ``response_status`` works only on servers before 1.0, which
        removed it; newer ones ignore it.
        """

        params: dict[str, Any] = {
            "limit": limit,
        }
        if older_than:
            params["older_than"] = older_than
        if response_status:
            params["response_status"] = response_status
        if search:
            params["search"] = search
        if reason:
            params["reason"] = reason

        # Support extra parameters like time_from_millis, time_to_millis
        params.update(kwargs)

        return self.request("GET", "/control/querylog", params=params)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a configuration read, so its served
    # shape is the closed named model; the hand-registered tool returns the
    # model and the client method returns it too.
    def _get_query_log_config(self) -> QueryLogConfigView:
        """Get query log configuration."""
        return QueryLogConfigView.from_upstream(
            self.request("GET", "/control/querylog/config")
        )

    def set_query_log_config(
        self,
        enabled: bool,
        interval: int,
        anonymize_client_ip: bool,
        ignored: list[str] | None = None,
        ignored_enabled: bool | None = None,
    ) -> dict[str, Any]:
        """Set query log configuration; ``interval`` is in milliseconds.

        The ignored host list keeps its stored value when it is not given.
        """
        changes = {
            "enabled": enabled,
            "interval": interval,
            "anonymize_client_ip": anonymize_client_ip,
            "ignored": ignored,
            "ignored_enabled": ignored_enabled,
        }
        data = self._merged("/control/querylog/config", tuple(changes), changes)
        return self.request("PUT", "/control/querylog/config/update", data=data)

    def reset_stats(self) -> dict[str, Any]:
        """Reset all statistics to zeroes."""
        return self.request("POST", "/control/stats_reset")

    # Row CONN-ADGUARD-HOME-AGENT-R007: a configuration read, so its served
    # shape is the closed named model; the hand-registered tool returns the
    # model and the client method returns it too.
    def _get_stats_config(self) -> StatsConfigView:
        """Get statistics parameters."""
        return StatsConfigView.from_upstream(
            self.request("GET", "/control/stats/config")
        )

    def set_stats_config(
        self,
        interval: int,
        enabled: bool | None = None,
        ignored: list[str] | None = None,
        ignored_enabled: bool | None = None,
    ) -> dict[str, Any]:
        """Set statistics parameters; ``interval`` is in milliseconds.

        A parameter that is not given keeps its stored value.
        """
        changes = {
            "interval": interval,
            "enabled": enabled,
            "ignored": ignored,
            "ignored_enabled": ignored_enabled,
        }
        data = self._merged("/control/stats/config", tuple(changes), changes)
        return self.request("PUT", "/control/stats/config/update", data=data)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write (it empties the query log), so
    # it carries the explicit destructive declaration and its hand-registered
    # tool is served destructive behind the confirmation gate.
    @destructive_operation
    def _clear_query_log(self) -> dict[str, Any]:
        """Clear query log."""
        return self.request("POST", "/control/querylog_clear")

    def list_rewrites(self) -> list[dict[str, Any]]:
        """List DNS rewrites."""
        return self.request("GET", "/control/rewrite/list")

    def add_rewrite(self, domain: str, answer: str) -> dict[str, Any]:
        """Add a DNS rewrite."""
        return self.request(
            "POST", "/control/rewrite/add", data={"domain": domain, "answer": answer}
        )

    def delete_rewrite(self, domain: str, answer: str) -> dict[str, Any]:
        """Delete a DNS rewrite."""
        return self.request(
            "POST", "/control/rewrite/delete", data={"domain": domain, "answer": answer}
        )

    def update_rewrite(
        self, target: dict[str, Any], update: dict[str, Any]
    ) -> dict[str, Any]:
        """Update a DNS rewrite."""
        return self.request(
            "PUT", "/control/rewrite/update", data={"target": target, "update": update}
        )

    def get_dhcp_status(self) -> dict[str, Any]:
        """Get DHCP status."""
        return self.request("GET", "/control/dhcp/status")

    def set_dhcp_config(self, config: dict[str, Any]) -> dict[str, Any]:
        """Set DHCP configuration."""
        return self.request("POST", "/control/dhcp/set_config", data=config)

    def add_dhcp_static_lease(self, mac: str, ip: str, hostname: str) -> dict[str, Any]:
        """Add a static DHCP lease."""
        return self.request(
            "POST",
            "/control/dhcp/add_static_lease",
            data={"mac": mac, "ip": ip, "hostname": hostname},
        )

    def remove_dhcp_static_lease(
        self, mac: str, ip: str, hostname: str
    ) -> dict[str, Any]:
        """Remove a static DHCP lease."""
        return self.request(
            "POST",
            "/control/dhcp/remove_static_lease",
            data={"mac": mac, "ip": ip, "hostname": hostname},
        )

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write (it replaces the access
    # list); the effect mechanism declares it destructive, so its generated
    # tool is served destructive behind the confirmation gate. It is defined
    # before access_list because the served surface binds a tool name to a
    # client method by suffix, and adguard_home_set_access_list ends in
    # _access_list as well: the exact method has to come first.
    def set_access_list(
        self,
        allowed_clients: list[str] | None = None,
        disallowed_clients: list[str] | None = None,
        blocked_hosts: list[str] | None = None,
    ) -> dict[str, Any]:
        """Set the access lists; a list that is not given keeps its stored value.

        An empty list clears that list.
        """
        changes = {
            "allowed_clients": allowed_clients,
            "disallowed_clients": disallowed_clients,
            "blocked_hosts": blocked_hosts,
        }
        data = self._merged("/control/access/list", tuple(changes), changes)
        return self.request("POST", "/control/access/set", data=data)

    def access_list(self) -> dict[str, Any]:
        """Get access list."""
        return self.request("GET", "/control/access/list")

    # Row CONN-ADGUARD-HOME-AGENT-R010: a POST; private, served by hand behind
    # the confirmation gate.
    @destructive_operation
    def _search_clients(self, query: str) -> list[dict[str, Any]]:
        """Find clients by exact IP address, CIDR, MAC address or ClientID."""

        return self.request(
            "POST", "/control/clients/search", data={"clients": [{"id": query}]}
        )

    def get_profile(self) -> dict[str, Any]:
        """Get current user info."""
        return self.request("GET", "/control/profile")

    def update_profile(self, profile_data: dict[str, Any]) -> dict[str, Any]:
        """Change the user's language or theme; the rest keeps its value."""
        stored = self._merged("/control/profile", ("name", "language", "theme"), {})
        data = {**stored, **profile_data}
        return self.request("PUT", "/control/profile/update", data=data)

    def login(self, user: str, password: str) -> dict[str, Any]:
        """Perform administrator log-in."""
        return self.request(
            "POST", "/control/login", data={"name": user, "password": password}
        )

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write (it ends the administrator
    # session) even though its verb is a read verb, so it carries the explicit
    # destructive declaration and its hand-registered tool is served
    # destructive behind the confirmation gate.
    @destructive_operation
    def _logout(self) -> dict[str, Any]:
        """Perform administrator log-out."""
        return self.request("GET", "/control/logout")

    def get_dhcp_interfaces(self) -> dict[str, Any]:
        """Get available interfaces."""
        return self.request("GET", "/control/dhcp/interfaces")

    # Row CONN-ADGUARD-HOME-AGENT-R010: a POST; private, served by hand behind
    # the confirmation gate.
    @destructive_operation
    def _find_active_dhcp(self, interface: str) -> dict[str, Any]:
        """Search for an active DHCP server on the network."""
        return self.request(
            "POST", "/control/dhcp/find_active_dhcp", data={"interface": interface}
        )

    def update_dhcp_static_lease(
        self, mac: str, ip: str, hostname: str
    ) -> dict[str, Any]:
        """Update a static DHCP lease."""
        return self.request(
            "POST",
            "/control/dhcp/update_static_lease",
            data={"mac": mac, "ip": ip, "hostname": hostname},
        )

    def reset_dhcp(self) -> dict[str, Any]:
        """Reset DHCP configuration."""
        return self.request("POST", "/control/dhcp/reset")

    def reset_dhcp_leases(self) -> dict[str, Any]:
        """Reset DHCP leases."""
        return self.request("POST", "/control/dhcp/reset_leases")

    def get_rewrite_settings(self) -> dict[str, Any]:
        """Get rewrite settings."""
        return self.request("GET", "/control/rewrite/settings")

    def update_rewrite_settings(self, enabled: bool) -> dict[str, Any]:
        """Update rewrite settings."""
        return self.request(
            "PUT", "/control/rewrite/settings/update", data={"enabled": enabled}
        )

    # Row CONN-ADGUARD-HOME-AGENT-R009: the TLS replies carry the whole TLS
    # configuration, whose schema includes the private key, so every TLS
    # operation returns the closed view without it.
    def _get_tls_status(self) -> TlsView:
        """Returns TLS configuration and its status."""
        return TlsView.from_upstream(self.request("GET", "/control/tls/status"))

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write (it replaces the TLS
    # configuration), so it carries the explicit destructive declaration and
    # its hand-registered tool is served destructive behind the confirmation
    # gate. The endpoint answers with the new TLS configuration, so the
    # served shape is the closed TLS view.
    @destructive_operation
    def _configure_tls(self, config: dict[str, Any]) -> TlsView:
        """Updates current TLS configuration."""
        return TlsView.from_upstream(
            self.request("POST", "/control/tls/configure", data=config)
        )

    # Row CONN-ADGUARD-HOME-AGENT-R010: a POST; private, served by hand behind
    # the confirmation gate.
    @destructive_operation
    def _validate_tls(self, config: dict[str, Any]) -> TlsView:
        """Checks if the current TLS configuration is valid."""
        return TlsView.from_upstream(
            self.request("POST", "/control/tls/validate", data=config)
        )

    # Row CONN-ADGUARD-HOME-AGENT-R007: value-bearing — the endpoint returns
    # a free-form Apple profile document, a payload that cannot be closed
    # into fixed fields, so the tool is destructive behind its confirmation
    # gate and serves the closed receipt model.
    @destructive_operation
    def _get_doh_mobile_config(self, host: str, client_id: str) -> AppleProfileReceipt:
        """Get DNS over HTTPS .mobileconfig."""

        params = {"host": host, "client_id": client_id}

        return AppleProfileReceipt.from_upstream(
            self.request("GET", "/control/apple/doh.mobileconfig", params=params)
        )

    # Row CONN-ADGUARD-HOME-AGENT-R007: value-bearing — the endpoint returns
    # a free-form Apple profile document, a payload that cannot be closed
    # into fixed fields, so the tool is destructive behind its confirmation
    # gate and serves the closed receipt model.
    @destructive_operation
    def _get_dot_mobile_config(self, host: str, client_id: str) -> AppleProfileReceipt:
        """Get DNS over TLS .mobileconfig."""
        params = {"host": host, "client_id": client_id}
        return AppleProfileReceipt.from_upstream(
            self.request("GET", "/control/apple/dot.mobileconfig", params=params)
        )
