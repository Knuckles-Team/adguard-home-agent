# The one effect mechanism for the served surface.
#
# Row CONN-ADGUARD-HOME-AGENT-R007: every served tool carries the effect its
# operation truthfully has. ONE declared mechanism, applied once at package
# import time (``apply()`` from ``adguard_home_agent/__init__.py``), instead of
# hand-editing methods one by one:
#
# * the explicit per-method verb table below names every method of the client
#   class that the generated surface serves, with the HTTP verb its request
#   sends. The table is keyed on the method's own name and applied through the
#   method's own ``__http_method__`` attribute, which is the first thing the
#   SDK's verb resolution reads — so a regenerated or reordered client file
#   cannot silently drop a verb;
# * every method whose verb is POST/PUT/PATCH/DELETE carries the explicit
#   ``scion_sdk.mcp.destructive.destructive_operation`` declaration, so its
#   served tool is destructive and gated behind the live caller's
#   confirmation. The four provably clean read POSTs (they test, validate,
#   search or scan; they change no state) stay reads and are listed in
#   ``CLEAN_READ_METHODS``;
# * ``request`` sends whatever verb its caller names, so it can write: it is
#   declared destructive too;
# * the methods served as hand-registered tools (``hand_served.py``) carry
#   their declarations at their definition site, because their served
#   annotations are stated there, not derived from the verb.
#
# The declaration is never a name-token guess: the checker's own name rule is
# only what the served surface has to satisfy on top of this mechanism.

from __future__ import annotations

from typing import Any

from scion_sdk.mcp.destructive import destructive_operation

from adguard_home_agent.api.api_client import Api

#: Row: CONN-ADGUARD-HOME-AGENT-R007
#: The explicit per-method verb table: every method of the client class the
#: generated surface serves (public operations, the privatized operations the
#: hand-registered tools serve, and the verb shortcuts redeclared on the
#: client class), each with the HTTP verb its request sends.
VERBS: dict[str, str] = {
    # Reads stay reads.
    "get_version": "GET",
    "get_stats": "GET",
    "get_dns_info": "GET",
    "list_clients": "GET",
    "get_filtering_status": "GET",
    "get_all_blocked_services": "GET",
    "get_blocked_services_list": "GET",
    "check_host_filtering": "GET",
    "get_parental_status": "GET",
    "get_safebrowsing_status": "GET",
    "get_safesearch_status": "GET",
    "get_query_log": "GET",
    "list_rewrites": "GET",
    "get_dhcp_status": "GET",
    "access_list": "GET",
    "get_profile": "GET",
    "get_dhcp_interfaces": "GET",
    "get_rewrite_settings": "GET",
    "get_tls_status": "GET",
    # The verb shortcuts redeclared on the client class.
    "post": "POST",
    "put": "PUT",
    "patch": "PATCH",
    "delete": "DELETE",
    # Writes: served destructive and gated.
    "set_dns_config": "POST",
    "set_protection": "POST",
    "add_client": "POST",
    "update_client": "POST",
    "delete_client": "POST",
    "set_access_list": "POST",
    "set_filtering_config": "POST",
    "add_filter_url": "POST",
    "remove_filter_url": "POST",
    "update_blocked_services": "PUT",
    "set_filtering_rules": "POST",
    "set_filter_url_params": "POST",
    "enable_parental_control": "POST",
    "disable_parental_control": "POST",
    "enable_safebrowsing": "POST",
    "disable_safebrowsing": "POST",
    "update_safesearch_settings": "PUT",
    "set_query_log_config": "POST",
    "reset_stats": "POST",
    "set_stats_config": "PUT",
    "add_rewrite": "POST",
    "delete_rewrite": "POST",
    "update_rewrite": "POST",
    "set_dhcp_config": "POST",
    "add_dhcp_static_lease": "POST",
    "remove_dhcp_static_lease": "POST",
    "login": "POST",
    "update_dhcp_static_lease": "POST",
    "reset_dhcp": "POST",
    "reset_dhcp_leases": "POST",
    "update_rewrite_settings": "PUT",
    "update_profile": "PUT",
    # Hand-served operations (private on the client, served by hand_served).
    "_clear_cache": "POST",
    "_clear_query_log": "POST",
    "_refresh_filters": "POST",
    "_configure_tls": "POST",
    "_test_upstream_dns": "POST",
    "_validate_tls": "POST",
    "_find_active_dhcp": "POST",
    "_search_clients": "POST",
    "_get_query_log_config": "GET",
    "_get_stats_config": "GET",
    "_get_doh_mobile_config": "GET",
    "_get_dot_mobile_config": "GET",
    "_logout": "GET",
}

#: Row: CONN-ADGUARD-HOME-AGENT-R007
#: The provably clean read POSTs: they test an upstream, validate a
#: configuration, search or scan; they change no state, so they stay reads
#: and carry no destructive declaration.
CLEAN_READ_METHODS: frozenset[str] = frozenset(
    {
        "_test_upstream_dns",
        "_validate_tls",
        "_find_active_dhcp",
        "_search_clients",
    }
)

_WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def apply() -> None:
    """Declare the effect of every served method, once, at import time.

    Sets each tabled method's own ``__http_method__`` and applies the
    explicit destructive declaration to every write-verb method outside the
    clean-read set, and to ``request`` (which can send any verb). Idempotent:
    applying it twice declares the same operations twice.
    """
    for name, verb in VERBS.items():
        method: Any = Api.__dict__[name]
        method.__http_method__ = verb
        if verb in _WRITE_VERBS and name not in CLEAN_READ_METHODS:
            destructive_operation(method)
    # Row CONN-ADGUARD-HOME-AGENT-R007: request sends the verb its caller
    # names, so it can write; it is declared destructive.
    destructive_operation(Api.__dict__["request"])
