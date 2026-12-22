# Hand-registered tools for the operations the generated surface cannot serve
# correctly.
#
# Row CONN-ADGUARD-HOME-AGENT-R007. Why hand-served: scion-sdk 0.17 derives a
# generated operation tool's annotations from its HTTP verb (a GET/HEAD verb is
# served read-only and never destructive) and its output schema from plain-JSON
# return hints only. So a generated tool can neither serve a closed named model
# nor state an effect the verb rule contradicts. The connector therefore hides
# these operations from the generated surface (the client methods are private)
# and serves each tool here with:
#
# * an explicit effect annotation, stated from the operation's truth and the
#   explicit declaration on its client method: the served effect follows the
#   declaration, never the tool name, so a destructive operation is served
#   destructive and NOT read-only (a tool that is read-only cannot be
#   destructive),
# * the closed named output model as its return type where the served shape is
#   a configuration read or a receipt the checker requires closed,
# * the SDK confirmation gate (``guard_destructive``) for every destructive
#   operation, so an unconfirmed call is refused before the client runs.
#
# The tool names are the served names the fleet contract already knows
# (``adguard_home_<operation>``), so every consumer sees the same surface.

from typing import Annotated, Any

from fastmcp import Context, FastMCP
from fastmcp.dependencies import Depends
from pydantic import Field
from scion_sdk.mcp.concurrency import run_blocking
from scion_sdk.mcp.destructive import guard_destructive
from scion_sdk.mcp.method_tools import GATED_TAG, GRANULAR_TAG, OPERATION_TAG

from adguard_home_agent.auth import get_client
from adguard_home_agent.closed_views import (
    AppleProfileReceipt,
    QueryLogConfigView,
    RewriteListView,
    StatsConfigView,
    TlsView,
)

#: Every served tool carries the fleet operation tags, generated or hand.
_TAGS = {"api", GRANULAR_TAG, OPERATION_TAG, GATED_TAG}

#: A read: served read-only, no gate.
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False}
#: A destructive operation: a write, or a read whose payload could hold a
#: secret-capable value. Served destructive and NOT read-only — read-only and
#: destructive together say nothing — and gated: the call is refused unless
#: the live caller confirmed.
WRITE = {"readOnlyHint": False, "destructiveHint": True}

_CONFIRM_DESCRIPTION = (
    "Explicitly confirm this destructive operation. Needed only when the "
    "client cannot answer a confirmation prompt."
)


def register_hand_served_tools(mcp: FastMCP) -> None:
    """Register the hand-served tools with their effects and closed models."""

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; served destructive, gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_clear_cache(
        ctx: Context,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Clear the DNS cache.

        Destructive: it empties the cache. Refused unless the live caller
        confirmed.
        """
        refused = await guard_destructive(ctx, "clear_cache", {}, confirm=confirm)
        if refused is not None:
            return refused
        return await run_blocking(client._clear_cache)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; served destructive, gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_clear_query_log(
        ctx: Context,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Clear the query log.

        Destructive: it empties the query log. Refused unless the live caller
        confirmed.
        """
        refused = await guard_destructive(ctx, "clear_query_log", {}, confirm=confirm)
        if refused is not None:
            return refused
        return await run_blocking(client._clear_query_log)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; served destructive, gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_refresh_filters(
        ctx: Context,
        whitelist: bool = False,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Refresh all filter lists.

        Destructive: it re-downloads every filter list. Refused unless the
        live caller confirmed.
        """
        refused = await guard_destructive(
            ctx, "refresh_filters", {"whitelist": whitelist}, confirm=confirm
        )
        if refused is not None:
            return refused
        return await run_blocking(client._refresh_filters, whitelist)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; served destructive, gated.
    # The reply is the new TLS configuration, so the served shape is the
    # closed TLS view.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_configure_tls(
        ctx: Context,
        config: dict[str, Any],
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> TlsView:
        """Update the current TLS configuration.

        Destructive: it replaces the TLS configuration. Refused unless the
        live caller confirmed. The reply is the new configuration and its
        validation result, without key material.
        """
        refused = await guard_destructive(
            ctx, "configure_tls", {"config": config}, confirm=confirm
        )
        if refused is not None:
            return refused
        return await run_blocking(client._configure_tls, config)

    # Row CONN-ADGUARD-HOME-AGENT-R010: a POST; served destructive, gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_test_upstream_dns(
        ctx: Context,
        upstreams: list[str],
        bootstrap_dns: list[str] | None = None,
        fallback_dns: list[str] | None = None,
        private_upstream: list[str] | None = None,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Test the upstream configuration.

        It changes no setting, but the server contacts every named address.
        Refused unless the live caller confirmed.
        """
        refused = await guard_destructive(
            ctx,
            "test_upstream_dns",
            {
                "upstreams": upstreams,
                "bootstrap_dns": bootstrap_dns,
                "fallback_dns": fallback_dns,
                "private_upstream": private_upstream,
            },
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(
            client._test_upstream_dns,
            upstreams,
            bootstrap_dns,
            fallback_dns,
            private_upstream,
        )

    # Row CONN-ADGUARD-HOME-AGENT-R010: a POST; served destructive, gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_validate_tls(
        ctx: Context,
        config: dict[str, Any],
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> TlsView:
        """Check whether a TLS configuration is valid.

        It changes no setting, but the server reads the certificate and key
        files the configuration names. Refused unless the live caller
        confirmed. The reply has no key material.
        """
        refused = await guard_destructive(
            ctx, "validate_tls", {"config": config}, confirm=confirm
        )
        if refused is not None:
            return refused
        return await run_blocking(client._validate_tls, config)

    # Row CONN-ADGUARD-HOME-AGENT-R009: the upstream object has the private
    # key fields; served read-only through the closed view without them.
    @mcp.tool(tags=_TAGS, annotations=READ_ONLY)
    async def adguard_home_get_tls_status(
        client=Depends(get_client),
    ) -> TlsView:
        """Get the TLS configuration and its validation result.

        The reply has no key material.
        """
        return await run_blocking(client._get_tls_status)

    # Row CONN-ADGUARD-HOME-AGENT-R009: these two reach any endpoint,
    # including the one that ends the session; served destructive, gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_get(
        ctx: Context,
        endpoint: str,
        params: dict[str, Any] | None = None,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> Any:
        """Send a GET request to one endpoint, for example /control/status.

        Destructive: an endpoint can end the session or return a value-bearing
        document. Refused unless the live caller confirmed.
        """
        refused = await guard_destructive(
            ctx,
            f"get {endpoint}",
            {"endpoint": endpoint, "params": params},
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(client.get, endpoint, params=params)

    # Row CONN-ADGUARD-HOME-AGENT-R009: see adguard_home_get.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_head(
        ctx: Context,
        endpoint: str,
        params: dict[str, Any] | None = None,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> Any:
        """Send a HEAD request to one endpoint.

        Destructive: an endpoint can end the session. Refused unless the live
        caller confirmed.
        """
        refused = await guard_destructive(
            ctx,
            f"head {endpoint}",
            {"endpoint": endpoint, "params": params},
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(client.head, endpoint, params=params)

    # Row CONN-ADGUARD-HOME-AGENT-R010: a POST; served destructive, gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_find_active_dhcp(
        ctx: Context,
        interface: str,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Search for an active DHCP server on the network.

        It changes no setting, but the server sends a DHCP request on the
        interface. Refused unless the live caller confirmed.
        """
        refused = await guard_destructive(
            ctx, "find_active_dhcp", {"interface": interface}, confirm=confirm
        )
        if refused is not None:
            return refused
        return await run_blocking(client._find_active_dhcp, interface)

    # Row CONN-ADGUARD-HOME-AGENT-R010: a POST; served destructive, gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_search_clients(
        ctx: Context,
        query: str,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> Any:
        """Find clients by exact IP address, CIDR, MAC address or ClientID.

        It changes no setting. Refused unless the live caller confirmed,
        because the operation is a POST.
        """
        refused = await guard_destructive(
            ctx, "search_clients", {"query": query}, confirm=confirm
        )
        if refused is not None:
            return refused
        return await run_blocking(client._search_clients, query)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a configuration read with the closed
    # named model; served read-only, no gate.
    @mcp.tool(tags=_TAGS, annotations=READ_ONLY)
    async def adguard_home_get_query_log_config(
        client=Depends(get_client),
    ) -> QueryLogConfigView:
        """Get the query log configuration.

        The served shape is the closed allowlist view
        ``QueryLogConfigView``; a new upstream field cannot leak through.
        """
        return await run_blocking(client._get_query_log_config)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a configuration read with the closed
    # named model; served read-only, no gate.
    @mcp.tool(tags=_TAGS, annotations=READ_ONLY)
    async def adguard_home_get_stats_config(
        client=Depends(get_client),
    ) -> StatsConfigView:
        """Get the statistics configuration.

        The served shape is the closed allowlist view ``StatsConfigView``; a
        new upstream field cannot leak through.
        """
        return await run_blocking(client._get_stats_config)

    # Row CONN-ADGUARD-HOME-AGENT-R007: value-bearing — the endpoint returns
    # a free-form Apple profile document — so the tool is destructive behind
    # the confirmation gate and serves the closed receipt model.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_get_doh_mobile_config(
        ctx: Context,
        host: str,
        client_id: str,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> AppleProfileReceipt:
        """Get the DNS over HTTPS .mobileconfig profile.

        Destructive: the response is a free-form profile document that could
        hold a secret-capable value, so the call is refused unless the live
        caller confirmed and the served shape is the closed receipt model
        ``AppleProfileReceipt``.
        """
        refused = await guard_destructive(
            ctx,
            "get_doh_mobile_config",
            {"host": host, "client_id": client_id},
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(client._get_doh_mobile_config, host, client_id)

    # Row CONN-ADGUARD-HOME-AGENT-R007: value-bearing — the endpoint returns
    # a free-form Apple profile document — so the tool is destructive behind
    # the confirmation gate and serves the closed receipt model.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_get_dot_mobile_config(
        ctx: Context,
        host: str,
        client_id: str,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> AppleProfileReceipt:
        """Get the DNS over TLS .mobileconfig profile.

        Destructive: the response is a free-form profile document that could
        hold a secret-capable value, so the call is refused unless the live
        caller confirmed and the served shape is the closed receipt model
        ``AppleProfileReceipt``.
        """
        refused = await guard_destructive(
            ctx,
            "get_dot_mobile_config",
            {"host": host, "client_id": client_id},
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(client._get_dot_mobile_config, host, client_id)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write (it ends the administrator
    # session); served destructive and gated.
    @mcp.tool(tags=_TAGS, annotations=WRITE)
    async def adguard_home_logout(
        ctx: Context,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """End the administrator session.

        Destructive: it logs the administrator out. Refused unless the live
        caller confirmed.
        """
        refused = await guard_destructive(ctx, "logout", {}, confirm=confirm)
        if refused is not None:
            return refused
        return await run_blocking(client._logout)

    # Row CONN-ADGUARD-HOME-AGENT-R010: the reply is a bare list, so the tool
    # serves it under a named model with its length.
    @mcp.tool(tags=_TAGS, annotations=READ_ONLY)
    async def adguard_home_list_rewrites(
        client=Depends(get_client),
    ) -> RewriteListView:
        """List the DNS rewrites, with their number."""
        return RewriteListView.from_upstream(await run_blocking(client.list_rewrites))
