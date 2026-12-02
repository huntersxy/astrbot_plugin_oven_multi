"""Compatibility helpers for AstrBot 4.29 and 4.30 host APIs.

AstrBot 4.30 replaced the session service/plugin managers with configuration
overrides and moved the native agent settings from ``agent_runner`` to
``agent.config``. These helpers keep one call site for both layouts.
"""

from __future__ import annotations

from typing import Any

try:
    from astrbot.core.star.session_llm_manager import (
        SessionServiceManager as _LegacySessionService,
    )
except ImportError:  # AstrBot >= 4.30
    _LegacySessionService = None

try:
    from astrbot.core.star.session_plugin_manager import (
        SessionPluginManager as _LegacySessionPlugin,
    )
except ImportError:  # AstrBot >= 4.30
    _LegacySessionPlugin = None


def agent_config(host_config: Any) -> dict:
    """Return the native agent settings for the host's configuration layout."""
    if not isinstance(host_config, dict):
        return {}
    agent = host_config.get("agent")
    if isinstance(agent, dict) and isinstance(agent.get("config"), dict):
        return agent["config"]
    runner = host_config.get("agent_runner")
    if isinstance(runner, dict) and isinstance(runner.get("config"), dict):
        return runner["config"]
    return {}


def agent_config_target(host_config: Any) -> str:
    """Return the dotted configuration path used for display and records."""
    if isinstance(host_config, dict) and isinstance(host_config.get("agent"), dict):
        return "agent.config"
    return "agent_runner.config"


async def should_process_llm(context: Any, event: Any) -> bool:
    """Whether the host permits an LLM request in this session."""
    if _LegacySessionService is not None:
        return await _LegacySessionService.should_process_llm_request(event)
    config = context.get_config(event.unified_msg_origin)
    return bool((config.get("provider_settings") or {}).get("enable", True))


async def plugin_enabled(context: Any, umo: str, plugin_name: str) -> bool:
    """Whether the host enables this plugin for the session."""
    if _LegacySessionPlugin is not None:
        return await _LegacySessionPlugin.is_plugin_enabled_for_session(umo, plugin_name)
    config = context.get_config(umo)
    if plugin_name in (config.get("disabled_plugins") or []):
        return False
    plugin_set = config.get("plugin_set", ["*"])
    if isinstance(plugin_set, list) and "*" not in plugin_set:
        return plugin_name in plugin_set
    return True
