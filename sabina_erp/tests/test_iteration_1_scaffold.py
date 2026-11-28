"""Iteration 1 verification tests: Frappe app scaffold, hooks, assets, and Docker stack."""

from __future__ import annotations

import pathlib
import unittest

import yaml

APP_ROOT = pathlib.Path(__file__).resolve().parents[2]
PKG_ROOT = APP_ROOT / "sabina_erp"


class TestIteration1Scaffold(unittest.TestCase):
    def test_required_frappe_app_files_exist(self):
        required = [
            APP_ROOT / "pyproject.toml",
            APP_ROOT / "setup.py",
            APP_ROOT / "MANIFEST.in",
            APP_ROOT / "README.md",
            PKG_ROOT / "__init__.py",
            PKG_ROOT / "modules.txt",
            PKG_ROOT / "patches.txt",
            PKG_ROOT / "hooks.py",
            PKG_ROOT / "install.py",
            PKG_ROOT / "public" / "css" / "sabina_erp.css",
            PKG_ROOT / "public" / "js" / "sabina_erp.js",
            PKG_ROOT / "public" / "images" / "sabina_logo.svg",
        ]
        for path in required:
            self.assertTrue(path.exists(), f"Missing required Frappe app file: {path}")

    def test_hooks_metadata_and_palette(self):
        import sabina_erp.hooks as hooks

        self.assertEqual(hooks.app_name, "sabina_erp")
        self.assertEqual(hooks.app_title, "SABINA ERP")
        self.assertIn("erpnext", hooks.required_apps)
        self.assertIn("frappe", hooks.required_apps)
        self.assertEqual(hooks.after_install, "sabina_erp.install.after_install")
        self.assertEqual(hooks.after_migrate, "sabina_erp.install.after_migrate")
        self.assertTrue(len(hooks.fixtures) >= 4)

        css = (PKG_ROOT / "public" / "css" / "sabina_erp.css").read_text(encoding="utf-8")
        for color in ("#0D5550", "#B9684D", "#FAF7F0", "#292B2A", "#EAE8E2"):
            self.assertIn(color, css, f"Missing brand palette color {color} in sabina_erp.css")

    def test_docker_compose_valid_yaml_and_services(self):
        compose_path = APP_ROOT / "docker" / "docker-compose.yml"
        self.assertTrue(compose_path.exists())
        data = yaml.safe_load(compose_path.read_text(encoding="utf-8"))
        services = data.get("services", {})
        for svc in ("db", "redis-cache", "redis-queue", "configurator", "backend", "frontend", "websocket", "scheduler"):
            self.assertIn(svc, services, f"Missing service {svc} in docker-compose.yml")


if __name__ == "__main__":
    unittest.main()
