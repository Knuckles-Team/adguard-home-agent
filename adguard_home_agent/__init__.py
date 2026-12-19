#!/usr/bin/env python

from scion_sdk.connector import Connector

from adguard_home_agent import effects
from adguard_home_agent.api.api_client import Api
from adguard_home_agent.auth import get_client
from adguard_home_agent.hand_served import register_hand_served_tools
from adguard_home_agent.mcp_server import _INSTRUCTIONS

# Row CONN-ADGUARD-HOME-AGENT-R007: the one effect mechanism runs when the
# connector is imported, so the served surface is built from declared effects.
effects.apply()

connector = Connector(
    api=Api,
    get_client=get_client,
    instructions=_INSTRUCTIONS,
    verbose_register=register_hand_served_tools,
)
