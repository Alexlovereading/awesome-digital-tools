"""End-to-end tests for the MCP server: speak JSON-RPC over stdio to the real process."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "mcp-server" / "server.py"


class MCPClient:
    def __init__(self) -> None:
        self.proc = subprocess.Popen(
            [sys.executable, str(SERVER)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, cwd=str(ROOT),
        )
        self._id = 0

    def request(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        msg = {"jsonrpc": "2.0", "id": self._id, "method": method}
        if params is not None:
            msg["params"] = params
        assert self.proc.stdin and self.proc.stdout
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise AssertionError(f"no response; stderr={self.proc.stderr.read() if self.proc.stderr else ''}")
        return json.loads(line)

    def notify(self, method: str, params: dict | None = None) -> None:
        assert self.proc.stdin
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def call(self, name: str, arguments: dict | None = None) -> tuple[bool, object]:
        r = self.request("tools/call", {"name": name, "arguments": arguments or {}})
        content = r["result"]["content"][0]["text"]
        return r["result"].get("isError", False), json.loads(content)

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        self.proc.wait(timeout=5)


class TestMCPServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT / "exports" / "tools.json").exists():
            raise unittest.SkipTest("run scripts/export.py first")
        cls.client = MCPClient()

    @classmethod
    def tearDownClass(cls):
        cls.client.close()

    def test_initialize(self):
        r = self.client.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}})
        res = r["result"]
        self.assertEqual(res["protocolVersion"], "2025-06-18")
        self.assertEqual(res["serverInfo"]["name"], "awesome-digital-tools")
        self.assertIn("tools", res["capabilities"])
        self.assertIn("untrusted", res["instructions"].lower())
        self.client.notify("notifications/initialized")

    def test_tools_list_has_fourteen_read_only_tools(self):
        r = self.client.request("tools/list")
        names = [t["name"] for t in r["result"]["tools"]]
        expected = {
            "search_tools", "get_tool", "list_categories", "search_by_capability", "find_free_tools",
            "find_open_source_tools", "find_self_hosted_tools", "find_no_signup_tools",
            "find_api_enabled_tools", "find_mcp_servers", "compare_tools", "get_tool_sources",
            "get_recently_added_tools", "get_catalog_statistics",
        }
        self.assertEqual(set(names), expected)
        self.assertEqual(len(names), 14)
        for t in r["result"]["tools"]:
            self.assertIn("inputSchema", t)
            self.assertTrue(t["description"])
            # read-only: no tool may describe a write/side effect
            for word in ("create ", "delete ", "update ", "write "):
                self.assertNotIn(word, t["name"])

    def test_ping(self):
        self.assertEqual(self.client.request("ping")["result"], {})

    def test_search_returns_ranked_paginated_results(self):
        err, data = self.client.call("search_tools", {"query": "api testing", "limit": 3})
        self.assertFalse(err)
        self.assertEqual(data["limit"], 3)
        self.assertLessEqual(len(data["results"]), 3)
        self.assertGreater(data["total"], 0)
        self.assertIn("has_more", data)
        ids = [r["id"] for r in data["results"]]
        self.assertTrue(any(i in ids for i in ("bruno", "postman", "hoppscotch", "insomnia", "httpie")))

    def test_search_is_deterministic(self):
        a = self.client.call("search_tools", {"query": "pdf"})[1]
        b = self.client.call("search_tools", {"query": "pdf"})[1]
        self.assertEqual([r["id"] for r in a["results"]], [r["id"] for r in b["results"]])

    def test_pagination_is_stable(self):
        one = self.client.call("search_tools", {"query": "notes", "limit": 2, "offset": 0})[1]
        two = self.client.call("search_tools", {"query": "notes", "limit": 2, "offset": 2})[1]
        self.assertEqual(one["total"], two["total"])
        self.assertFalse(set(r["id"] for r in one["results"]) & set(r["id"] for r in two["results"]))

    def test_limit_is_validated_not_clamped(self):
        self.assertTrue(self.client.call("search_tools", {"query": "", "limit": 5000})[0])
        self.assertTrue(self.client.call("search_tools", {"query": "", "limit": 0})[0])
        self.assertTrue(self.client.call("search_tools", {"query": "", "limit": -1})[0])
        self.assertTrue(self.client.call("search_tools", {"query": "", "limit": "10"})[0])
        self.assertTrue(self.client.call("search_tools", {"query": "", "limit": True})[0])
        self.assertTrue(self.client.call("search_tools", {"query": "", "offset": -5})[0])
        self.assertTrue(self.client.call("search_tools", {"query": "", "offset": 1.5})[0])
        self.assertTrue(self.client.call("search_tools", {"query": 42})[0])
        ok, data = self.client.call("search_tools", {"query": "", "limit": 50})
        self.assertFalse(ok)
        self.assertLessEqual(data["limit"], 50)

    def test_invalid_filter_values_are_errors(self):
        ok, payload = self.client.call("search_tools", {"query": "pdf", "flag": "bogus"})
        self.assertTrue(ok)
        self.assertEqual(payload["error"], "invalid_args")
        ok, payload = self.client.call("search_tools", {"query": "pdf", "category": "not-a-category"})
        self.assertTrue(ok)
        self.assertEqual(payload["error"], "invalid_args")
        ok, payload = self.client.call("search_tools", {"query": "pdf", "pricing": "weird"})
        self.assertTrue(ok)
        self.assertEqual(payload["error"], "invalid_args")
        ok, payload = self.client.call("search_tools", {"query": "x" * 500})
        self.assertEqual(payload["error"], "invalid_args")

    def test_missing_id_and_bad_compare_args(self):
        ok, payload = self.client.call("get_tool", {})
        self.assertEqual(payload["error"], "invalid_args")
        ok, payload = self.client.call("get_tool_sources", {})
        self.assertEqual(payload["error"], "invalid_args")
        for bad in ({}, {"ids": "bruno,hoppscotch"}, {"ids": ["bruno"]}, {"ids": ["bruno", 3]},
                    {"ids": ["bruno", "hoppscotch", "x", "y", "z", "w"]}, {"ids": ["bruno", "nope"]}):
            ok, payload = self.client.call("compare_tools", bad)
            self.assertTrue(ok, bad)
            self.assertIn(payload["error"], ("invalid_args", "not_found"), bad)

    def test_no_raw_exception_text_is_returned(self):
        for name, args in (("search_tools", {"limit": "many"}), ("get_tool", {"id": 7}),
                           ("search_by_capability", {"capability": 9})):
            ok, payload = self.client.call(name, args)
            text = json.dumps(payload)
            self.assertNotIn("ValueError", text)
            self.assertNotIn("Traceback", text)
            self.assertEqual(payload.get("error"), "invalid_args")

    def test_malformed_arguments_type(self):
        r = self.client.request("tools/call", {"name": "search_tools", "arguments": ["not", "an", "object"]})
        self.assertTrue(r["result"]["isError"])
        body = json.loads(r["result"]["content"][0]["text"])
        self.assertEqual(body["error"], "invalid_args")

    def test_unknown_method_and_missing_tool_name(self):
        r = self.client.request("does/not/exist")
        self.assertEqual(r["error"]["code"], -32601)
        r = self.client.request("tools/call", {"arguments": {}})
        self.assertEqual(r["error"]["code"], -32602)

    def test_get_tool_and_missing_tool(self):
        err, t = self.client.call("get_tool", {"id": "bruno"})
        self.assertFalse(err)
        self.assertEqual(t["name"], "Bruno")
        self.assertIn("verification", t)
        err2, payload = self.client.call("get_tool", {"id": "does-not-exist"})
        self.assertTrue(err2)
        self.assertEqual(payload["error"], "not_found")

    def test_list_categories(self):
        err, data = self.client.call("list_categories", {"parent_only": True})
        self.assertFalse(err)
        self.assertEqual(len(data["categories"]), 8)
        self.assertTrue(all(c["parent"] is None for c in data["categories"]))

    def test_search_by_capability(self):
        err, data = self.client.call("search_by_capability", {"capability": "metadata-removal"})
        self.assertFalse(err)
        ids = {r["id"] for r in data["results"]}
        self.assertTrue({"exiftool", "exifcleaner", "metaryo"} <= ids)
        err2, payload = self.client.call("search_by_capability", {})
        self.assertTrue(err2)

    def test_flag_finders(self):
        for tool, field in (("find_free_tools", "pricing"), ("find_open_source_tools", "open_source"),
                            ("find_self_hosted_tools", "self_hosted"), ("find_no_signup_tools", "no_signup"),
                            ("find_api_enabled_tools", "api"), ("find_mcp_servers", "mcp")):
            err, data = self.client.call(tool, {"limit": 50})
            self.assertFalse(err, tool)
            self.assertGreater(data["total"], 0, tool)
            for row in data["results"]:
                if tool == "find_free_tools":
                    self.assertIn(row["pricing"], ("free", "open_source"))
                else:
                    self.assertIs(row[field], True, f"{tool} returned {row['id']} with {field}={row[field]}")

    def test_compare_tools(self):
        err, data = self.client.call("compare_tools", {"ids": ["bruno", "postman"]})
        self.assertFalse(err)
        self.assertEqual(data["compared"], 2)
        err2, payload = self.client.call("compare_tools", {"ids": ["bruno"]})
        self.assertTrue(err2)
        err3, payload3 = self.client.call("compare_tools", {"ids": ["bruno", "nope"]})
        self.assertTrue(err3)
        self.assertEqual(payload3["error"], "not_found")

    def test_get_tool_sources(self):
        err, data = self.client.call("get_tool_sources", {"id": "bruno"})
        self.assertFalse(err)
        self.assertTrue(data["verification"]["sources"])
        self.assertIn(data["verification"]["status"], ("verified", "maintainer_submitted", "stale"))

    def test_recently_added_and_statistics(self):
        err, data = self.client.call("get_recently_added_tools", {"limit": 5})
        self.assertFalse(err)
        self.assertEqual(len(data["results"]), 5)
        err2, stats = self.client.call("get_catalog_statistics", {})
        self.assertFalse(err2)
        self.assertGreater(stats["total_tools"], 100)
        self.assertIn("verified", stats["verification"])

    def test_unknown_tool_and_method(self):
        err, payload = self.client.call("delete_everything", {})
        self.assertTrue(err)
        self.assertEqual(payload["error"], "unknown_tool")
        r = self.client.request("resources/read", {"uri": "x"})
        self.assertIn("error", r)

    def test_no_write_tools_registered(self):
        tools = [t["name"] for t in self.client.request("tools/list")["result"]["tools"]]
        for name in tools:
            for bad in ("add_", "create_", "delete_", "remove_", "update_", "write_", "submit_"):
                self.assertFalse(name.startswith(bad), name)


if __name__ == "__main__":
    unittest.main()
