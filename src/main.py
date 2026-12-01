#!/usr/bin/env python3

import json
import os
import sys
import time

import requests
from pycti import OpenCTIConnectorHelper


class OffensiveAgencyConnector:
    def __init__(self):
        self.helper = OpenCTIConnectorHelper(
            {
                "opencti": {
                    "url": os.environ.get("OPENCTI_URL", "http://opencti:8080"),
                    "token": os.environ.get("OPENCTI_TOKEN"),
                    "ssl_verify": os.environ.get("OPENCTI_SSL_VERIFY", "true").lower() == "true",
                },
                "connector": {
                    "id": os.environ.get("CONNECTOR_ID"),
                    "type": "EXTERNAL_IMPORT",
                    "name": os.environ.get("CONNECTOR_NAME", "Offensive.Agency"),
                    "scope": os.environ.get(
                        "CONNECTOR_SCOPE", "identity,tool,indicator,relationship"
                    ),
                    "confidence_level": int(os.environ.get("CONNECTOR_CONFIDENCE_LEVEL", 60)),
                    "log_level": os.environ.get("CONNECTOR_LOG_LEVEL", "info"),
                    "duration_period": os.environ.get("CONNECTOR_DURATION_PERIOD", "P1D"),
                },
            }
        )

        self.feed_url = os.environ.get(
            "OFFENSIVE_AGENCY_URL",
            "https://www.offensive.agency/api/v1/feeds/stix.json",
        )
        self.timeout = int(os.environ.get("OFFENSIVE_AGENCY_TIMEOUT", 180))
        self.duration_period = os.environ.get("CONNECTOR_DURATION_PERIOD", "P1D")
        self.etag = None

    def _fetch_stix_bundle(self):
        headers = {}
        if self.etag:
            headers["If-None-Match"] = self.etag

        self.helper.log_info(f"Fetching STIX feed from {self.feed_url}")

        try:
            response = requests.get(
                self.feed_url,
                headers=headers,
                timeout=self.timeout,
            )

            if response.status_code == 304:
                self.helper.log_info("Feed unchanged (304 Not Modified)")
                return None

            response.raise_for_status()
            self.etag = response.headers.get("ETag")

            bundle = response.json()

            if not isinstance(bundle, dict) or bundle.get("type") != "bundle":
                raise ValueError("Response is not a valid STIX 2.1 bundle")

            object_count = len(bundle.get("objects", []))
            self.helper.log_info(f"Successfully fetched bundle with {object_count} objects")
            return bundle

        except requests.RequestException as e:
            self.helper.log_error(f"Failed to fetch feed: {e}")
            raise
        except json.JSONDecodeError as e:
            self.helper.log_error(f"Invalid JSON in response: {e}")
            raise

    def process_message(self):
        self.helper.log_info("Starting Offensive.Agency import")

        try:
            bundle = self._fetch_stix_bundle()

            if bundle is None:
                self.helper.log_info("Nothing to import (feed unchanged)")
                return

            work_id = self.helper.api.work.initiate_work(
                self.helper.connect_id,
                "Offensive.Agency STIX import",
            )

            self.helper.send_stix2_bundle(
                json.dumps(bundle),
                update=True,
                work_id=work_id,
            )

            self.helper.api.work.to_processed(work_id, "Import completed successfully")

            self.helper.log_info("STIX bundle successfully sent to OpenCTI")

        except Exception as e:
            self.helper.log_error(f"Import failed: {e}")

    def run(self):
        self.helper.log_info("Offensive.Agency connector started")
        self.helper.schedule_iso(
            message_callback=self.process_message,
            duration_period=self.duration_period,
        )


if __name__ == "__main__":
    try:
        connector = OffensiveAgencyConnector()
        connector.run()
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        time.sleep(10)
        sys.exit(1)
