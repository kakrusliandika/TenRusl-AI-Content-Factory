"""Offline contract tests; never connect to external registries or Docker."""
import json
import os
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from test_factory import H
import test_control
from factory import control_assistant, control_diagnostics

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import compose_config, bootstrap, control_models

class AssistantTests(unittest.TestCase):
    def test_rules_and_credential_exclusion(self):
        row={"id":"x","state":"FAILED","error_code":"STORAGE","service":"n8n","action":"install","logs":[{"message":"SECRET-PASSWORD-IN-RAW-LOG"}],"updated":2}
        agent={"root_free_mib":1000,"data_free_mib":9000,"memory_available_mib":2400,"docker_ready":True,"secret":"SENSITIVE"}
        client=MagicMock()
        client.__enter__.return_value=client
        client.post.return_value.json.return_value={"choices":[{"message":{"content":"Disk root tidak cukup."}}]}
        with patch.object(control_assistant.httpx,"Client",return_value=client):
            result=control_assistant.diagnose(row,agent,{"n8n"})
        self.assertEqual(result["mode"],"LOCAL_AI")
        self.assertTrue(result["advisory_only"])
        payload=client.post.call_args.kwargs["json"]
        self.assertNotIn("SECRET-PASSWORD",json.dumps(payload))
        self.assertNotIn("SENSITIVE",json.dumps(payload))
        self.assertEqual(client.post.call_args.args[0],"http://llama:8080/v1/chat/completions")
    def test_offline_fallback(self):
        import httpx
        with patch.object(control_assistant.httpx,"Client",side_effect=httpx.ConnectError("unavailable")):
            result=control_assistant.diagnose({"id":"offline","state":"FAILED","error_code":"PORT","service":"n8n","action":"install"}, {},{"n8n"})
        self.assertEqual(result["mode"],"RULE_BASED")
        self.assertIn("Port",result["title"])
        self.assertEqual(control_diagnostics.classify("no space left on device"),"STORAGE")
        self.assertEqual(control_diagnostics.classify("permission denied"),"PERMISSION")
    def test_compose_selection(self):
        base=compose_config.args({"FACTORY_DB":"sqlite","FACTORY_DEPLOYMENT":"local"})
        active=compose_config.args({"FACTORY_DB":"sqlite","FACTORY_DEPLOYMENT":"local","FACTORY_LLAMA":"true"})
        self.assertFalse(any("compose.llama.yml" in x for x in base))
        self.assertTrue(any("compose.llama.yml" in x for x in active))
        self.assertIn("6dd44a1fb35d11b5d1b28902876ce3cc9e882d0e",control_models.MODELS["model-assistant"])
    def test_llama_network_isolation_contract(self):
        content=(ROOT/"deploy/compose.llama.yml").read_text()
        self.assertNotIn("ports:",content)
        self.assertIn("networks: [ai_assist]",content)
        self.assertIn("read_only: true",content)
        self.assertIn("@sha256:",content)
        self.assertIn("internal: true",(ROOT/"compose.yml").read_text())
    def test_doctor_rejects_remote_context(self):
        with patch.dict(os.environ,{"DOCKER_HOST":"tcp://remote.example:2375"}):
            with self.assertRaisesRegex(RuntimeError,"local daemon"): bootstrap.doctor({},skip_host_agent=True)

class DiagnosisApiTest(unittest.TestCase):
    setUp=test_control.ControlTest.setUp
    tearDown=test_control.ControlTest.tearDown
    login=test_control.ControlTest.login
    # Reuse baseline setup; don't inherit the baseline tests twice.
    def test_diagnosis_requires_admin_csrf_and_failure(self):
        ident="c"*32
        route="/api/control/operations/"+ident+"/diagnose"
        (self.spool/"status"/(ident+".json")).write_text(json.dumps({"id":ident,"state":"FAILED","service":"n8n","action":"install","error_code":"STORAGE","updated":time.time()}))
        self.assertEqual(self.client.post(route,headers=H).status_code,401)
        self.assertEqual(self.login().status_code,200)
        self.assertEqual(self.client.post(route).status_code,403)
        with patch.object(control_assistant.httpx,"Client",side_effect=control_assistant.httpx.ConnectError("offline")):
            r=self.client.post(route,headers=H)
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()["code"],"STORAGE")
        self.assertEqual(r.json()["mode"],"RULE_BASED")
        (self.spool/"status"/(ident+".json")).write_text(json.dumps({"id":ident,"state":"SUCCEEDED"}))
        self.assertEqual(self.client.post(route,headers=H).status_code,409)
