"""Regression checks for versioned docs and the shared deployment selection."""
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("compose_config", ROOT/"scripts/compose_config.py")
compose_config = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compose_config)

class DeploymentDocsTests(unittest.TestCase):
    def test_embedded_guides_match_docs(self):
        docs = ROOT/"docs"
        embedded = ROOT/"apps/backend/factory/guides"
        def files(folder):
            return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*.md")}
        self.assertEqual(files(docs), files(embedded))

    def test_local_doc_links(self):
        files = list((ROOT/"docs").rglob("*.md")) + [ROOT/"README.md", ROOT/"deploy/README.md"]
        for p in files:
            for target in re.findall(r"\]\(([^\s)]+)\)", p.read_text(encoding="utf-8")):
                target = target.split("#", 1)[0]
                if target and not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                    self.assertTrue((p.parent/target).exists(), f"{p}: {target}")

    def test_shared_overlay_selection(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(compose_config, "ROOT", Path(temp)):
            base = {"FACTORY_DB":"sqlite", "FACTORY_DEPLOYMENT":"local"}
            for flag, name in (("FACTORY_N8N","n8n"), ("FACTORY_LLAMA","llama"),
                               ("FACTORY_9ROUTER","9router"), ("FACTORY_FREELLMAPI","freellmapi"),
                               ("FACTORY_OLLAMA","ollama"), ("FACTORY_SEARXNG","searxng"),
                               ("FACTORY_INSTABOX_BIND","instabox-lite")):
                self.assertIn(str(Path(temp)/f"deploy/compose.{name}.yml"), compose_config.args(base|{flag:"true"}))
            args = compose_config.args(base|{"FACTORY_DB":"postgres","FACTORY_DEPLOYMENT":"vps"})
            self.assertIn(str(Path(temp)/"deploy/compose.postgres.yml"), args)
            self.assertIn(str(Path(temp)/"deploy/compose.vps.yml"), args)
            self.assertNotIn(str(Path(temp)/"deploy/compose.n8n.yml"), args)
            override = Path(temp)/"compose.gateway.instabox.yml"
            override.touch()
            self.assertNotIn(str(override), compose_config.args(base|{"FACTORY_9ROUTER":"true"}))
            self.assertIn(str(override), compose_config.args(base|{"FACTORY_9ROUTER":"true", "FACTORY_FREELLMAPI":"true"}))

    def test_native_devcontainer_does_not_provision(self):
        cfg = json.loads((ROOT/".devcontainer/devcontainer.json").read_text())
        self.assertEqual(cfg["forwardPorts"], [8000])
        self.assertNotIn("install --profile", cfg["postCreateCommand"])
        self.assertNotIn("docker compose up", cfg["postCreateCommand"])

    @unittest.skipUnless(os.name == "posix", "POSIX Docker command shim")
    def test_config_check_rejects_missing_config_and_only_validates(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            shutil.copytree(ROOT/"scripts",path/"scripts",ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(ROOT/"apps/backend/factory",path/"apps/backend/factory",ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copyfile(ROOT/".env.example",path/".env.example")
            fake=path/"docker"
            fake.write_text("#!"+sys.executable+"\nimport sys\nfrom pathlib import Path\nPath('docker-invocation.json').write_text(__import__('json').dumps(sys.argv[1:]))\n")
            fake.chmod(0o700)
            env=os.environ | {"PATH":str(path)+os.pathsep+os.environ["PATH"]}
            base=[sys.executable,str(path/"scripts/manage.py")]
            def run(*args):
                return subprocess.run([*base,*args],env=env,cwd=path,text=True,capture_output=True,timeout=30)
            self.assertNotEqual(run("config-check").returncode,0)
            self.assertFalse((path/".env").exists())
            self.assertEqual(run("install","--profile","lite","--prepare-only").returncode,0)
            (path/"monitor.env").unlink()
            self.assertNotEqual(run("config-check").returncode,0)
            self.assertFalse((path/"monitor.env").exists())
            (path/"monitor.env").touch()
            result=run("config-check")
            self.assertEqual(result.returncode,0,result.stderr)
            invocation=json.loads((path/"docker-invocation.json").read_text())
            self.assertEqual(invocation[-2:],["config","--quiet"])
            self.assertNotIn("up",invocation)
            password=next(line[15:] for line in (path/".env").read_text().splitlines() if line.startswith("ADMIN_PASSWORD="))
            self.assertNotIn(password,result.stdout+result.stderr)

    @unittest.skipUnless(os.environ.get("TEST_COMPOSE_CONFIG") == "1", "requires Docker Compose CLI")
    def test_actual_compose_matrix(self):
        # All credentials below are isolated synthetic config-only values.
        # Do not deploy, fetch any image, start, or create volumes.
        with tempfile.TemporaryDirectory() as temp, patch.object(compose_config, "ROOT", Path(temp)):
            path = Path(temp)
            shutil.copyfile(ROOT/"compose.yml",path/"compose.yml")
            shutil.copytree(ROOT/"deploy",path/"deploy")
            (path/"monitor.env").touch()
            env = dict(line.split("=",1) for line in (ROOT/".env.example").read_text().splitlines() if "=" in line and not line.startswith("#"))
            for k in ("ADMIN_PASSWORD","AUTOMATION_TOKEN","DB_PASSWORD","N8N_ENCRYPTION_KEY","ROUTER_PASSWORD","ROUTER_JWT","ROUTER_API_SECRET","FREEAPI_ENCRYPTION_KEY","SEARXNG_SECRET"):
                env[k] = "a"*64
            env.update(FACTORY_DOMAIN="factory.example.invalid",ROUTER_IMAGE="example.invalid/router:config-test",FREELLMAPI_IMAGE="example.invalid/free:config-test",OLLAMA_IMAGE="example.invalid/ollama:config-test",OLLAMA_MODEL="test",SEARXNG_IMAGE="example.invalid/searxng:config-test")
            scenarios = {
                "mini-lite": {},
                "core": {"FACTORY_DB":"postgres"},
                "standard":{"FACTORY_DB":"postgres","FACTORY_N8N":"true","FACTORY_LLAMA":"true"},
                "full-ai":{"FACTORY_DB":"postgres","FACTORY_LLAMA":"true","FACTORY_N8N":"true","FACTORY_9ROUTER":"true","FACTORY_FREELLMAPI":"true","FACTORY_OLLAMA":"true"},
                "full-components":{"FACTORY_DB":"postgres",**{"FACTORY_"+x.upper():"true" for x in compose_config.SERVICES}},
                "vps":{"FACTORY_DB":"postgres","FACTORY_DEPLOYMENT":"vps","COOKIE_SECURE":"true"},
                "instabox":{"FACTORY_INSTABOX_BIND":"true","FACTORY_N8N":"true","FACTORY_9ROUTER":"true","FACTORY_FREELLMAPI":"true","FACTORY_SEARXNG":"true","FACTORY_OLLAMA":"true","FACTORY_LLAMA":"true"}
            }
            for key, changes in scenarios.items():
                with self.subTest(scenario=key):
                    values=env|changes
                    (path/".env").write_text("\n".join(k+"="+v for k,v in values.items())+"\n")
                    clean={k:v for k,v in os.environ.items() if k not in values and not k.startswith("COMPOSE_") and k not in ("DOCKER_HOST","DOCKER_CONTEXT")}
                    subprocess.run([*compose_config.args(values),"config","--quiet"],cwd=path,env=clean,check=True,timeout=60)

if __name__ == "__main__":
    unittest.main()
