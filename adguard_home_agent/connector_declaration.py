"""What AdGuard Home provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
The ``PROFILE`` block is what the README and the connector page are rendered from.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Run an AdGuard Home DNS filter: read statistics and the query log, and change "
        "filters, rewrites, clients, DHCP and protection settings."
    ),
    asks=(
        "What were my most-queried and most-blocked domains today?",
        "Add a DNS rewrite that points nas.home.example to 192.168.1.20.",
        "Is ads.example.net blocked, and by which filter?",
    ),
    example=ProfileExample(
        tool="adguard_home_get_stats",
        arguments={},
        text="Returns overall query and blocking statistics; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Status and statistics",
            can_do="Read the version and status, query statistics and their settings, or reset the statistics.",
            tools=(
                "adguard_home_get_version",
                "adguard_home_get_stats",
                "adguard_home_get_stats_config",
                "adguard_home_set_stats_config",
                "adguard_home_reset_stats",
            ),
        ),
        ProfilePurpose(
            purpose="Query log",
            can_do="Read the query log and its settings, change them or clear the log.",
            tools=(
                "adguard_home_get_query_log",
                "adguard_home_get_query_log_config",
                "adguard_home_set_query_log_config",
                "adguard_home_clear_query_log",
            ),
        ),
        ProfilePurpose(
            purpose="Filtering",
            can_do="Check a host name, read and set filtering, add, change, remove or refresh filter lists, and edit your own rules.",
            tools=(
                "adguard_home_check_host_filtering",
                "adguard_home_get_filtering_status",
                "adguard_home_set_filtering_config",
                "adguard_home_set_filtering_rules",
                "adguard_home_add_filter_url",
                "adguard_home_set_filter_url_params",
                "adguard_home_remove_filter_url",
                "adguard_home_refresh_filters",
                "adguard_home_set_protection",
            ),
        ),
        ProfilePurpose(
            purpose="Safe browsing and parental control",
            can_do="Read, enable or disable safe browsing, safe search, parental control and blocked services.",
            tools=(
                "adguard_home_*_safebrowsing*",
                "adguard_home_*_safesearch*",
                "adguard_home_*_parental_*",
                "adguard_home_get_all_blocked_services",
                "adguard_home_get_blocked_services_list",
                "adguard_home_update_blocked_services",
            ),
        ),
        ProfilePurpose(
            purpose="DNS settings",
            can_do="Read and set general DNS parameters, test upstream servers, clear the cache and edit the access list.",
            tools=(
                "adguard_home_get_dns_info",
                "adguard_home_set_dns_config",
                "adguard_home_test_upstream_dns",
                "adguard_home_clear_cache",
                "adguard_home_access_list",
                "adguard_home_set_access_list",
            ),
        ),
        ProfilePurpose(
            purpose="DNS rewrites",
            can_do="List, add, change and delete DNS rewrites and change the rewrite settings.",
            tools=(
                "adguard_home_list_rewrites",
                "adguard_home_add_rewrite",
                "adguard_home_update_rewrite",
                "adguard_home_delete_rewrite",
                "adguard_home_get_rewrite_settings",
                "adguard_home_update_rewrite_settings",
            ),
        ),
        ProfilePurpose(
            purpose="Clients",
            can_do="List, search, add, update and delete the clients that have their own settings.",
            tools=(
                "adguard_home_list_clients",
                "adguard_home_search_clients",
                "adguard_home_add_client",
                "adguard_home_update_client",
                "adguard_home_delete_client",
            ),
        ),
        ProfilePurpose(
            purpose="DHCP",
            can_do="Read the DHCP status, find other DHCP servers, change the configuration, manage static leases and reset leases.",
            tools=(
                "adguard_home_get_dhcp_*",
                "adguard_home_find_active_dhcp",
                "adguard_home_set_dhcp_config",
                "adguard_home_*_dhcp_static_lease",
                "adguard_home_reset_dhcp",
                "adguard_home_reset_dhcp_leases",
            ),
        ),
        ProfilePurpose(
            purpose="Encryption",
            can_do="Read and validate the TLS settings, change them, and get mobile profiles for DNS over HTTPS and over TLS.",
            tools=(
                "adguard_home_get_tls_status",
                "adguard_home_validate_tls",
                "adguard_home_configure_tls",
                "adguard_home_get_doh_mobile_config",
                "adguard_home_get_dot_mobile_config",
            ),
        ),
        ProfilePurpose(
            purpose="Account",
            can_do="Log in and out and read or update the current user.",
            tools=(
                "adguard_home_login",
                "adguard_home_logout",
                "adguard_home_get_profile",
                "adguard_home_update_profile",
            ),
        ),
        ProfilePurpose(
            purpose="Raw API calls",
            can_do="Call any AdGuard Home API path directly with GET, HEAD, POST, PUT, PATCH or DELETE.",
            tools=(
                "adguard_home_request",
                "adguard_home_get",
                "adguard_home_head",
                "adguard_home_post",
                "adguard_home_put",
                "adguard_home_patch",
                "adguard_home_delete",
            ),
        ),
    ),
    settings=(
        ProfileSetting(
            name="ADGUARD_URL",
            required=True,
            meaning="The address of your AdGuard Home web interface.",
            example="http://adguard.example.com:3000",
        ),
        ProfileSetting(
            name="ADGUARD_USERNAME",
            required=True,
            meaning="The administrator user name.",
            example="admin",
        ),
        ProfileSetting(
            name="ADGUARD_PASSWORD",
            required=True,
            meaning="The administrator password.",
            example="your-password",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="AdGuard Home",
    profile=PROFILE,
)
