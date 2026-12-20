# Compatibility re-export of the AdGuard Home API client.
#
# Row CONN-ADGUARD-HOME-AGENT-R007: the client class lives in the
# ``adguard_home_agent.api`` package, where the fleet effect gate resolves
# it; this module keeps the documented import path
# ``adguard_home_agent.api_client`` working. One class, one definition:
# nothing here but the re-export.

from adguard_home_agent.api.api_client import Api

__all__ = ["Api"]
