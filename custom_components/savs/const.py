"""Constants for savs."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "savs"
ATTRIBUTION = "Data provided by SAVS / Wisualarm"

CONF_ACCOUNT_TYPE = "account_type"
ACCOUNT_TYPE_SAVS = "savs"
ACCOUNT_TYPE_WISUALARM = "wisualarm"
ACCOUNT_TYPE_FIRESAFE = "firesafe"
ACCOUNT_TYPES: list[str] = [
    ACCOUNT_TYPE_SAVS,
    ACCOUNT_TYPE_WISUALARM,
    ACCOUNT_TYPE_FIRESAFE,
]
DEFAULT_ACCOUNT_TYPE = ACCOUNT_TYPE_SAVS

APP_PROFILES: dict[str, dict[str, str]] = {
    ACCOUNT_TYPE_SAVS: {
        "apponshelves": "NL_OEM",
        "wisualarmappid": "13",
        "wisualarmAppId": "13",
    },
    ACCOUNT_TYPE_WISUALARM: {
        "apponshelves": "Wisualarm_APP",
        "wisualarmappid": "10",
        "wisualarmAppId": "10",
    },
    ACCOUNT_TYPE_FIRESAFE: {
        "apponshelves": "JK_OEM",
        "wisualarmappid": "14",
        "wisualarmAppId": "14",
    },
}
