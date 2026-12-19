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
# * an explicit effect annotation (the checker's name rule and the operation's
#   truth both satisfied),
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
    StatsConfigView,
    TlsConfigureReceipt,
)

#: Every served tool carries the fleet operation tags, generated or hand.
_TAGS = {"api", GRANULAR_TAG, OPERATION_TAG, GATED_TAG}

#: A provably clean read: served read-only, no gate.
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False}
#: The conflict class: the served-surface checker's name rule classes the tool
#: as a read (its name carries no write token) while the operation truthfully
#: writes or returns a payload that could hold a secret-capable value, so the
#: tool is served read-only AND destructive and gated; the gate, not the
#: annotation, is the protection.
CONFLICT = {"readOnlyHint": True, "destructiveHint": True}
#: A write the checker names as such: served destructive, not read-only.
WRITE = {"readOnlyHint": False, "destructiveHint": True}

_CONFIRM_DESCRIPTION = (
    "Explicitly confirm this destructive operation. Needed only when the "
    "client cannot answer a confirmation prompt."
)


def register_hand_served_tools(mcp: FastMCP) -> None:
    """Register the hand-served tools with their effects and closed models."""

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; conflict class.
    @mcp.tool(tags=_TAGS, annotations=CONFLICT)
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

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; conflict class.
    @mcp.tool(tags=_TAGS, annotations=CONFLICT)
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

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; conflict class.
    @mcp.tool(tags=_TAGS, annotations=CONFLICT)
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

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; conflict class. The name
    # carries the token "config", so the served shape is the closed receipt
    # model.
    @mcp.tool(tags=_TAGS, annotations=CONFLICT)
    async def adguard_home_configure_tls(
        ctx: Context,
        config: dict[str, Any],
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> TlsConfigureReceipt:
        """Update the current TLS configuration.

        Destructive: it replaces the TLS configuration. Refused unless the
        live caller confirmed. The served shape is the closed receipt model
        ``TlsConfigureReceipt``.
        """
        refused = await guard_destructive(
            ctx, "configure_tls", {"config": config}, confirm=confirm
        )
        if refused is not None:
            return refused
        return await run_blocking(client._configure_tls, config)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a write; conflict class.
    @mcp.tool(tags=_TAGS, annotations=CONFLICT)
    async def adguard_home_set_access_list(
        ctx: Context,
        allowed_clients: list[str] | None = None,
        disallowed_clients: list[str] | None = None,
        blocked_hosts: list[str] | None = None,
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Set the access list.

        Destructive: it replaces the access list. Refused unless the live
        caller confirmed.
        """
        refused = await guard_destructive(
            ctx,
            "set_access_list",
            {
                "allowed_clients": allowed_clients,
                "disallowed_clients": disallowed_clients,
                "blocked_hosts": blocked_hosts,
            },
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(
            client._set_access_list,
            allowed_clients,
            disallowed_clients,
            blocked_hosts,
        )

    # Row CONN-ADGUARD-HOME-AGENT-R007: a provably clean read POST; served
    # read-only, no gate.
    @mcp.tool(tags=_TAGS, annotations=READ_ONLY)
    async def adguard_home_test_upstream_dns(
        upstreams: list[str],
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Test the upstream configuration.

        A read: it tests the upstreams and changes no state.
        """
        return await run_blocking(client._test_upstream_dns, upstreams)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a provably clean read POST; served
    # read-only, no gate.
    @mcp.tool(tags=_TAGS, annotations=READ_ONLY)
    async def adguard_home_validate_tls(
        config: dict[str, Any],
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Check whether the current TLS configuration is valid.

        A read: it validates and changes no state.
        """
        return await run_blocking(client._validate_tls, config)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a provably clean read POST; served
    # read-only, no gate.
    @mcp.tool(tags=_TAGS, annotations=READ_ONLY)
    async def adguard_home_find_active_dhcp(
        interface: str,
        client=Depends(get_client),
    ) -> dict[str, Any]:
        """Search for an active DHCP server on the network.

        A read: it scans and changes no state.
        """
        return await run_blocking(client._find_active_dhcp, interface)

    # Row CONN-ADGUARD-HOME-AGENT-R007: a provably clean read POST; served
    # read-only, no gate.
    @mcp.tool(tags=_TAGS, annotations=READ_ONLY)
    async def adguard_home_search_clients(
        query: str,
        client=Depends(get_client),
    ) -> list[dict[str, Any]]:
        """Search for clients.

        A read: it searches and changes no state.
        """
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
    @mcp.tool(tags=_TAGS, annotations=CONFLICT)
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
    @mcp.tool(tags=_TAGS, annotations=CONFLICT)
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
