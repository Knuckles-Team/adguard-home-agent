# AdGuard Home

[Pages](https://knuckles-team.github.io/adguard-home-agent/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=adguard-home-agent) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/adguard-home-agent)](https://pypi.org/project/adguard-home-agent/) [![License](https://img.shields.io/pypi/l/adguard-home-agent)](LICENSE) [![CI](https://github.com/Knuckles-Team/adguard-home-agent/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/adguard-home-agent/actions/workflows/connector.yml)

Run an AdGuard Home DNS filter: read statistics and the query log, and change filters, rewrites, clients, DHCP and protection settings.

## What you can ask

- What were my most-queried and most-blocked domains today?
- Add a DNS rewrite that points nas.home.example to 192.168.1.20.
- Is ads.example.net blocked, and by which filter?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="AdGuard Home tools")`. Arbora serves this connector as the fleet server `adguard-home-agent`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `adguard-home-agent`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install adguard-home-agent
ADGUARD_URL=http://adguard.example.com:3000 ADGUARD_USERNAME=admin ADGUARD_PASSWORD=your-password adguard-home-agent --transport stdio
```

## Example

Returns overall query and blocking statistics; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "adguard-home-agent",
        "tool": "adguard_home_get_stats",
        "arguments": {},
    },
)
```

## Tools by purpose

71 tools; 26 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Status and statistics | Read the version and status, query statistics and their settings, or reset the statistics. | `adguard_home_reset_stats`, `adguard_home_set_stats_config` |
| Query log | Read the query log and its settings, change them or clear the log. | `adguard_home_clear_query_log`, `adguard_home_set_query_log_config` |
| Filtering | Check a host name, read and set filtering, add, change, remove or refresh filter lists, and edit your own rules. | `adguard_home_add_filter_url`, `adguard_home_refresh_filters`, `adguard_home_remove_filter_url`, `adguard_home_set_filter_url_params`, `adguard_home_set_filtering_config`, `adguard_home_set_filtering_rules`, `adguard_home_set_protection` |
| Safe browsing and parental control | Read, enable or disable safe browsing, safe search, parental control and blocked services. | `adguard_home_disable_parental_control`, `adguard_home_disable_safebrowsing`, `adguard_home_enable_parental_control`, `adguard_home_enable_safebrowsing`, `adguard_home_update_blocked_services`, `adguard_home_update_safesearch_settings` |
| DNS settings | Read and set general DNS parameters, test upstream servers, clear the cache and edit the access list. | `adguard_home_clear_cache`, `adguard_home_set_access_list`, `adguard_home_set_dns_config`, `adguard_home_test_upstream_dns` |
| DNS rewrites | List, add, change and delete DNS rewrites and change the rewrite settings. | `adguard_home_add_rewrite`, `adguard_home_delete_rewrite`, `adguard_home_update_rewrite`, `adguard_home_update_rewrite_settings` |
| Clients | List, search, add, update and delete the clients that have their own settings. | `adguard_home_add_client`, `adguard_home_delete_client`, `adguard_home_search_clients`, `adguard_home_update_client` |
| DHCP | Read the DHCP status, find other DHCP servers, change the configuration, manage static leases and reset leases. | `adguard_home_add_dhcp_static_lease`, `adguard_home_find_active_dhcp`, `adguard_home_remove_dhcp_static_lease`, `adguard_home_reset_dhcp`, `adguard_home_reset_dhcp_leases`, `adguard_home_set_dhcp_config`, `adguard_home_update_dhcp_static_lease` |
| Encryption | Read and validate the TLS settings, change them, and get mobile profiles for DNS over HTTPS and over TLS. | `adguard_home_configure_tls`, `adguard_home_validate_tls` |
| Account | Log in and out and read or update the current user. | `adguard_home_login`, `adguard_home_update_profile` |
| Raw API calls | Call any AdGuard Home API path directly with GET, HEAD, POST, PUT, PATCH or DELETE. | `adguard_home_delete`, `adguard_home_patch`, `adguard_home_post`, `adguard_home_put`, `adguard_home_request` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `ADGUARD_URL` | yes | The address of your AdGuard Home web interface. |
| `ADGUARD_USERNAME` | yes | The administrator user name. |
| `ADGUARD_PASSWORD` | yes | The administrator password. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
