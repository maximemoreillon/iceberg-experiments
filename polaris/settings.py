"""Settings shared by the Polaris scripts, read from the "polaris" entry of .pyiceberg.yaml.

The Polaris scripts can't import from utils (Python only looks in the running script's own
folder), so what they share lives here.
"""

from pyiceberg.utils.config import Config

_polaris = Config().get_catalog_config("polaris")

POLARIS_URL = _polaris["uri"].removesuffix("/api/catalog")  # http://localhost:8181
POLARIS_CATALOG = _polaris["warehouse"]  # lab
POLARIS_CLIENT_ID, POLARIS_CLIENT_SECRET = _polaris["credential"].split(":")
