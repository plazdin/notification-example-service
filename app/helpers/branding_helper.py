from settings.project_settings import project_settings as ps


def _branding() -> dict:
    """
    Built lazily (not at import time) so it always reflects the current project_settings,
    e.g. in tests that override ps.SYSTEM_CC_URL / ps.NEXUS_CC_URL.
    """
    return {
        # Kept exactly as the legacy generic email look ("ExampleApp" text, navy blue), so callers
        # that don't send system_name (e.g. Ares today) see no visual change.
        None: {
            "display_name": "ExampleApp",
            "primary": "#005073",
            "primary_2": "#005073",
            "cc_url_base": ps.SYSTEM_CC_URL or "https://example.com",
        },
        "NEXUS": {
            "display_name": "NEXUS",
            "primary": "#5C36C3",
            "primary_2": "#8D46FF",
            "cc_url_base": ps.NEXUS_CC_URL or "https://example.com",
        },
    }


def get_branding(system_name: str | None) -> dict:
    """
    Returns the branding config (display_name, primary, primary_2, cc_url_base) for a system_name.
    Falls back to the generic legacy branding if system_name is missing or unrecognized, so existing
    callers that don't send system_name (e.g. Ares today) keep getting the exact same email look as
    before.
    """
    branding_by_system = _branding()
    return branding_by_system.get((system_name or "").upper() or None, branding_by_system[None])
