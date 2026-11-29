import os
import subprocess
import sys
from pathlib import Path

import pytest
from django.core.management import call_command
from django.db import models

import dynamic_configs
from dynamic_configs.models import Config

pytestmark = pytest.mark.django_db

ROOT = Path(__file__).resolve().parents[3]


def test_changes_from_code_are_recorded():
    dynamic_configs.get_or_create("SITE_NAME", "str", "Example")
    dynamic_configs.update("SITE_NAME", "Renamed")
    dynamic_configs.delete("SITE_NAME")
    history = Config.history.filter(name="SITE_NAME").order_by("history_date", "history_id")
    assert [(row.history_type, row.value) for row in history] == [("+", "Example"), ("~", "Renamed"), ("-", "Renamed")]


def test_the_history_lives_in_the_sub_app():
    assert Config.history.model._meta.app_label == "dynamic_configs_simple_history"


def test_the_migrations_match_the_models():
    call_command("makemigrations", "dynamic_configs_simple_history", check=True, dry_run=True)


@pytest.mark.parametrize(
    ("setting", "value"),
    [
        ("SIMPLE_HISTORY_HISTORY_CHANGE_REASON_USE_TEXT_FIELD", True),
        ("SIMPLE_HISTORY_DATE_INDEX", False),
        ("SIMPLE_HISTORY_DATE_INDEX", "Composite"),
    ],
)
def test_the_migrations_match_the_models_whatever_simple_historys_settings(tmp_path, setting, value):
    # The historical model is built when Django starts, so each setting is checked in a process of its own.
    (tmp_path / "history_settings.py").write_text(
        f"from tests.settings import *  # noqa: F403\n\n{setting} = {value!r}\n"
    )
    python_path = [str(tmp_path), str(ROOT), *filter(None, [os.environ.get("PYTHONPATH")])]
    env = {**os.environ, "DJANGO_SETTINGS_MODULE": "history_settings", "PYTHONPATH": os.pathsep.join(python_path)}
    command = [
        sys.executable,
        "-m",
        "django",
        "makemigrations",
        "dynamic_configs_simple_history",
        "--check",
        "--dry-run",
    ]
    result = subprocess.run(command, env=env, capture_output=True, text=True, check=False)  # noqa: S603
    assert result.returncode == 0, result.stdout + result.stderr


def test_a_change_reason_is_a_text_field():
    field = Config.history.model._meta.get_field("history_change_reason")
    assert isinstance(field, models.TextField)
