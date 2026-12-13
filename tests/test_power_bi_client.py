import json
import os
import unittest
from unittest.mock import patch
from urllib.request import Request

from power_bi_mcp.client import PowerBIClient, PowerBIConfig


class PowerBIConfigTests(unittest.TestCase):
    def test_from_env_requires_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "POWER_BI_TENANT_ID"):
                PowerBIConfig.from_env()

    def test_from_env_reads_credentials_and_optional_workspace(self):
        env = {
            "POWER_BI_TENANT_ID": "tenant",
            "POWER_BI_CLIENT_ID": "client",
            "POWER_BI_CLIENT_SECRET": "secret",
            "POWER_BI_WORKSPACE_ID": "workspace",
        }
        with patch.dict(os.environ, env, clear=True):
            config = PowerBIConfig.from_env()

        self.assertEqual(config.tenant_id, "tenant")
        self.assertEqual(config.workspace_id, "workspace")


class PowerBIClientTests(unittest.TestCase):
    def setUp(self):
        self.config = PowerBIConfig("tenant", "client", "secret")

    def test_request_includes_bearer_token_and_decodes_json(self):
        captured = []

        def requester(request: Request) -> bytes:
            captured.append(request)
            return b'{"value": []}'

        client = PowerBIClient(
            self.config, token_provider=lambda: "test-token", requester=requester
        )
        result = client.request("GET", "groups")

        self.assertEqual(result, {"value": []})
        self.assertEqual(captured[0].get_method(), "GET")
        self.assertEqual(captured[0].get_header("Authorization"), "Bearer test-token")

    def test_request_serializes_json_body(self):
        captured = []

        def requester(request: Request) -> bytes:
            captured.append(request)
            return b""

        client = PowerBIClient(
            self.config, token_provider=lambda: "token", requester=requester
        )
        body = {"notifyOption": "NoNotification"}
        self.assertEqual(client.request("POST", "groups/id/refreshes", body), {})
        self.assertEqual(json.loads(captured[0].data), body)


if __name__ == "__main__":
    unittest.main()
