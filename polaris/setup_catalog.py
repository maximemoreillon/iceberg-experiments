"""One-time Polaris setup: create the catalog `lab`, stored under s3://warehouse/polaris on RustFS.

Run once after `docker compose --profile polaris up -d`: python polaris/setup_catalog.py
Safe to run again.

This uses Polaris's *management* API (Polaris-specific, not part of the Iceberg REST spec).
Everything after this, creating tables and writing data, goes through the standard Iceberg REST API.
"""

import requests

from settings import POLARIS_CATALOG, POLARIS_CLIENT_ID, POLARIS_CLIENT_SECRET, POLARIS_URL

MANAGEMENT_API = f"{POLARIS_URL}/api/management/v1"


def get_token() -> str:
    """OAuth2 client-credentials flow: trade client id + secret for a short-lived bearer token."""
    response = requests.post(
        f"{POLARIS_URL}/api/catalog/v1/oauth/tokens",
        data={
            "grant_type": "client_credentials",
            "client_id": POLARIS_CLIENT_ID,
            "client_secret": POLARIS_CLIENT_SECRET,
            "scope": "PRINCIPAL_ROLE:ALL",
        },
    )
    response.raise_for_status()
    return response.json()["access_token"]


def main() -> None:
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {get_token()}"

    existing = session.get(f"{MANAGEMENT_API}/catalogs").json()["catalogs"]
    if any(c["name"] == POLARIS_CATALOG for c in existing):
        print(f"Catalog '{POLARIS_CATALOG}' already exists.")
    else:
        response = session.post(
            f"{MANAGEMENT_API}/catalogs",
            json={
                "catalog": {
                    "name": POLARIS_CATALOG,
                    "type": "INTERNAL",  # Polaris owns the tables (vs. EXTERNAL: a read-only mirror)
                    "properties": {"default-base-location": "s3://warehouse/polaris"},
                    "storageConfigInfo": {
                        "storageType": "S3",
                        "allowedLocations": ["s3://warehouse/polaris"],  # tables can't live elsewhere
                        "endpoint": "http://localhost:9000",  # RustFS as seen by clients (your machine)
                        "endpointInternal": "http://rustfs:9000",  # RustFS as seen by Polaris (Docker network)
                        "pathStyleAccess": True,
                        "region": "us-east-1",
                    },
                }
            },
        )
        response.raise_for_status()
        print(f"Created catalog '{POLARIS_CATALOG}'.")

    # The root principal's role gets the catalog_admin role on new catalogs, but that role can only
    # manage the catalog itself. This grant lets it create tables and read/write their data.
    response = session.put(
        f"{MANAGEMENT_API}/catalogs/{POLARIS_CATALOG}/catalog-roles/catalog_admin/grants",
        json={"grant": {"type": "catalog", "privilege": "CATALOG_MANAGE_CONTENT"}},
    )
    response.raise_for_status()
    print("Granted CATALOG_MANAGE_CONTENT to catalog role catalog_admin.")

    print("\nCatalogs:")
    for c in session.get(f"{MANAGEMENT_API}/catalogs").json()["catalogs"]:
        print(f"  {c['name']}  {c['storageConfigInfo']['allowedLocations']}")


if __name__ == "__main__":
    main()
