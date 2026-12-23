import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "elements" / "english-to-code" / "english-to-code.py"


def _load_element_module():
    for name in ("chevron", "prairielearn"):
        sys.modules.setdefault(name, types.ModuleType(name))
    try:
        import lxml.html  # noqa: F401
    except ImportError:
        lxml = types.ModuleType("lxml")
        lxml_html = types.ModuleType("lxml.html")
        lxml.html = lxml_html
        sys.modules["lxml"] = lxml
        sys.modules["lxml.html"] = lxml_html
    spec = importlib.util.spec_from_file_location("english_to_code", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


element = _load_element_module()
CONFIG_FILENAME = "pl_english_to_code_llm_config.json"


class GenerationConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        root = Path(self.temp_dir.name)
        self.question_path = root / "question"
        self.question_files = self.question_path / "serverFilesQuestion"
        self.course_path = root / "course"
        self.course_files = self.course_path / "serverFilesCourse"
        self.question_files.mkdir(parents=True)
        self.course_files.mkdir(parents=True)
        self.data = {
            "options": {
                "question_path": str(self.question_path),
                "course_path": str(self.course_path),
                "server_files_course_path": str(self.course_files),
            }
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    def _write(self, path, value):
        path.write_text(json.dumps(value), encoding="utf-8")

    def test_question_config_wins_over_course_and_environment(self):
        self._write(
            self.question_files / CONFIG_FILENAME,
            {
                "proxy_url": "https://proxy.example",
                "token": "question-token",
                "model": "question-model",
            },
        )
        self._write(
            self.course_files / CONFIG_FILENAME,
            {
                "transport": "openai_compatible",
                "api_url": "https://course.example/v1/chat/completions",
                "api_key": "course-key",
                "model": "course-model",
            },
        )
        environment = {
            "ENGLISH_TO_SQL_TRANSPORT": "openai_compatible",
            "ENGLISH_TO_SQL_API_URL": "https://env.example/v1/chat/completions",
            "ENGLISH_TO_SQL_API_KEY": "env-key",
            "ENGLISH_TO_SQL_MODEL": "env-model",
        }
        with mock.patch.dict(os.environ, environment, clear=True):
            settings = element._generation_settings(self.data)
        self.assertEqual(settings["transport"], element.JOB_PROXY_TRANSPORT)
        self.assertEqual(settings["url"], "https://proxy.example")
        self.assertEqual(settings["model"], "question-model")

    def test_course_config_supports_direct_base_url(self):
        self._write(
            self.course_files / CONFIG_FILENAME,
            {
                "transport": "openai_compatible",
                "base_url": "https://gateway.example/v1/",
                "api_key": "course-key",
                "model": "course-model",
            },
        )
        with mock.patch.dict(os.environ, {}, clear=True):
            settings = element._generation_settings(self.data)
        self.assertEqual(settings["transport"], element.OPENAI_COMPATIBLE_TRANSPORT)
        self.assertEqual(
            settings["url"], "https://gateway.example/v1/chat/completions"
        )
        self.assertEqual(
            settings["location"],
            "serverFilesCourse/pl_english_to_code_llm_config.json",
        )

    def test_environment_is_the_local_fallback(self):
        environment = {
            "ENGLISH_TO_SQL_TRANSPORT": "openai_compatible",
            "ENGLISH_TO_SQL_BASE_URL": "https://gateway.example/v1",
            "ENGLISH_TO_SQL_API_KEY": "env-key",
            "ENGLISH_TO_SQL_MODEL": "env-model",
        }
        with mock.patch.dict(os.environ, environment, clear=True):
            settings = element._generation_settings(self.data)
        self.assertEqual(
            settings["url"], "https://gateway.example/v1/chat/completions"
        )
        self.assertEqual(settings["location"], "environment variables")

    def test_direct_call_uses_chat_completions_shape(self):
        settings = {
            "url": "https://gateway.example/v1/chat/completions",
            "token": "secret",
            "model": "test-model",
        }
        messages = [{"role": "user", "content": "hello"}]
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(
            {"choices": [{"message": {"content": "SELECT 1;"}}]}
        ).encode()
        with mock.patch.object(
            element.urllib.request, "urlopen", return_value=response
        ) as urlopen:
            text = element._direct_call(settings, messages)
        request = urlopen.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(text, "SELECT 1;")
        self.assertEqual(body, {"model": "test-model", "messages": messages})
        self.assertEqual(request.get_header("Authorization"), "Bearer secret")

    def test_direct_errors_show_safe_categories(self):
        cases = (
            (401, {}, "API key or token"),
            (429, {"error": {"code": "insufficient_quota"}}, "quota or billing"),
            (429, {"error": {"code": "rate_limit_exceeded"}}, "rate limit"),
            (400, {"error": {"code": "model_not_found"}}, "model is unavailable"),
            (400, {"error": {"code": "invalid_request"}}, "rejected"),
            (503, {}, "temporarily unavailable"),
        )
        for status, reply, expected in cases:
            with self.subTest(status=status, reply=reply):
                self.assertIn(expected, str(element._direct_error(status, reply)))

    def test_direct_mode_uses_one_model_call_per_poll(self):
        attrs = {"job_name": "job", "max_runs": 10}
        job = {
            "stage": 1,
            "pending": True,
            "direct_messages": [{"role": "user", "content": "first"}],
        }
        data = {"params": {"job": job}}
        settings = {"model": "test-model"}
        next_messages = [{"role": "user", "content": "second"}]
        with (
            mock.patch.object(
                element, "_direct_call", side_effect=["mapping", "SELECT 1;"]
            ) as direct_call,
            mock.patch.object(
                element,
                "_finish_stage",
                side_effect=[(next_messages, None), (None, "SELECT 1;")],
            ),
            mock.patch.object(element, "_log_event"),
        ):
            self.assertIsNone(
                element._advance_direct_job(data, attrs, job, "trace", settings)
            )
            self.assertEqual(job["direct_messages"], next_messages)
            code = element._advance_direct_job(data, attrs, job, "trace", settings)
        self.assertEqual(code, "SELECT 1;")
        self.assertFalse(job["pending"])
        self.assertEqual(job["left"], 9)
        self.assertEqual(direct_call.call_count, 2)


if __name__ == "__main__":
    unittest.main()
