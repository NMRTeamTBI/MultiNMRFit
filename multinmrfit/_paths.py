"""Per-user storage; never write into the installed package directory."""
from pathlib import Path

from platformdirs import user_cache_path, user_config_path


def defaults_path() -> Path:
    return user_config_path('MultiNMRFit') / 'default_conf.pickle'


def version_cache_path() -> Path:
    return user_cache_path('MultiNMRFit') / 'last_version.txt'
