# The AdGuard Home API client package.
#
# Row CONN-ADGUARD-HOME-AGENT-R007: the fleet effect gate resolves a
# connector's Api class through its ``api`` package and reads the explicit
# destructive declarations from the class's own methods, so the client class
# lives here. The root ``adguard_home_agent.api_client`` module re-exports
# the same class for the import path the repo docs and spec rows name.

from adguard_home_agent.api.api_client import Api

__all__ = ["Api"]
