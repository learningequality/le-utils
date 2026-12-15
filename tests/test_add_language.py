# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import importlib.util
import io
import json
import os
import subprocess
import sys
import types

import pytest

from le_utils.constants import languages

SCRIPT_PATH = os.path.join(os.path.dirname(__file__), "..", "scripts", "add_language.py")


class FakeLanguage(object):
    def __init__(self, code, name, native_name, script="Latn"):
        self.code, self.name, self.native_name, self.script = code, name, native_name, script

    def to_tag(self):
        return self.code

    def display_name(self):
        return self.name

    def autonym(self):
        return self.native_name

    def maximize(self):
        return self


def fake_langcodes(language_list):
    def get(tag):
        for language in language_list:
            if language.code == tag:
                return language
        raise ValueError(tag)

    def find(name):
        for language in language_list:
            if language.name == name:
                return language
        raise LookupError(name)

    module = types.ModuleType("langcodes")
    module.get = get
    module.find = find
    return module


@pytest.fixture
def known_languages():
    return []


@pytest.fixture
def add_language_script(monkeypatch, known_languages):
    pycountry = types.ModuleType("pycountry")
    pycountry.languages = types.SimpleNamespace(get=lambda **kwargs: None)
    monkeypatch.setitem(sys.modules, "langcodes", fake_langcodes(known_languages))
    monkeypatch.setitem(sys.modules, "pycountry", pycountry)
    return load_script()


def load_script():
    script = importlib.util.spec_from_file_location("add_language", SCRIPT_PATH)
    module = importlib.util.module_from_spec(script)
    script.loader.exec_module(module)
    return module


def refuse_to_run(*args, **kwargs):
    raise AssertionError("ran a process: {}".format(args))


def test_missing_libraries_raise_without_running_an_installer(monkeypatch):
    monkeypatch.setitem(sys.modules, "langcodes", None)
    monkeypatch.setitem(sys.modules, "pycountry", None)
    monkeypatch.setattr(subprocess, "Popen", refuse_to_run)
    monkeypatch.setattr(os, "system", refuse_to_run)

    with pytest.raises(ImportError):
        load_script()


def committed_spec_text():
    with io.open(os.path.join(os.path.dirname(__file__), "..", "spec", "constants-languages.json"), encoding="utf-8") as f:
        return f.read()


@pytest.fixture
def spec():
    return json.loads(committed_spec_text())


def stub_info(known_languages, code, name, native_name, script="Latn"):
    known_languages.append(FakeLanguage(code, name, native_name, script))


def test_main_saves_added_record_in_code_order(add_language_script, known_languages, monkeypatch, tmp_path):
    path = tmp_path / "constants-languages.json"
    path.write_text(committed_spec_text(), encoding="utf-8")
    monkeypatch.setattr(add_language_script, "SPEC_PATH", str(path))
    monkeypatch.setattr(sys, "argv", ["add_language.py", "pt-XX"])
    stub_info(known_languages, "pt-XX", "Portuguese (XX)", "Português (XX)")

    add_language_script.main()

    spec = json.loads(path.read_text(encoding="utf-8"))
    ids = [record["id"] for record in spec["records"]]
    index = ids.index("pt-XX")
    assert ids[index - 1 : index + 2] == ["pt-PT", "pt-XX", "qu"]
    assert spec["records"][index] == {
        "id": "pt-XX",
        "native_name": "Português (XX)",
        "primary_code": "pt",
        "subcode": "XX",
        "name": "Portuguese (XX)",
        "text_direction": languages.LTR_LANGUAGE,
        "alt_names": [],
        "alt_native_names": [],
    }


def test_code_without_subcode_has_null_subcode(add_language_script, known_languages, spec):
    stub_info(known_languages, "zzz", "Zzz", "Zzz")

    add_language_script.add_language(spec, "zzz")

    record = spec["records"][-1]
    assert (record["id"], record["primary_code"], record["subcode"]) == ("zzz", "zzz", None)


def test_rtl_language_gets_rtl_direction(add_language_script, known_languages, spec):
    stub_info(known_languages, "pt-XX", "X", "X", script="Arab")

    add_language_script.add_language(spec, "pt-XX")

    record = next(record for record in spec["records"] if record["id"] == "pt-XX")
    assert record["text_direction"] == languages.RTL_LANGUAGE


def test_existing_id_is_replaced(add_language_script, known_languages, spec):
    count = len(spec["records"])
    stub_info(known_languages, "pt-PT", "Replaced", "Substituído")

    add_language_script.add_language(spec, "pt-PT")

    matching = [record for record in spec["records"] if record["id"] == "pt-PT"]
    assert len(spec["records"]) == count
    assert [record["name"] for record in matching] == ["Replaced"]


def test_round_trip_reproduces_committed_spec(add_language_script, tmp_path):
    target = str(tmp_path / "constants-languages.json")

    add_language_script.save_spec(add_language_script.load_spec(add_language_script.SPEC_PATH), target)

    with io.open(target, encoding="utf-8") as f:
        assert f.read() == committed_spec_text()


@pytest.mark.parametrize("contents", [None, "{not json"])
def test_missing_or_unparseable_spec_exits_without_writing(add_language_script, known_languages, monkeypatch, tmp_path, contents):
    path = tmp_path / "constants-languages.json"
    if contents is not None:
        path.write_text(contents)
    monkeypatch.setattr(add_language_script, "SPEC_PATH", str(path))
    monkeypatch.setattr(sys, "argv", ["add_language.py", "pt-XX"])
    stub_info(known_languages, "pt-XX", "X", "X")

    with pytest.raises(SystemExit) as excinfo:
        add_language_script.main()

    assert excinfo.value.code != 0
    if contents is None:
        assert not path.exists()
    else:
        assert path.read_text() == contents


def test_language_name_is_found_when_not_a_tag(add_language_script, known_languages, spec):
    stub_info(known_languages, "haw", "Hawaiian", "ʻŌlelo Hawaiʻi")

    assert add_language_script.add_language(spec, "Hawaiian")

    record = next(record for record in spec["records"] if record["id"] == "haw")
    assert (record["name"], record["native_name"]) == ("Hawaiian", "ʻŌlelo Hawaiʻi")


def test_unknown_language_is_not_added(add_language_script, spec):
    records = list(spec["records"])

    assert not add_language_script.add_language(spec, "Nonexistent")

    assert spec["records"] == records


def test_interactive_session_saves_confirmed_language(add_language_script, known_languages, monkeypatch, tmp_path):
    path = tmp_path / "constants-languages.json"
    path.write_text(committed_spec_text(), encoding="utf-8")
    monkeypatch.setattr(add_language_script, "SPEC_PATH", str(path))
    monkeypatch.setattr(sys, "argv", ["add_language.py"])
    answers = iter(["pt-XX", "y", "", "y"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    stub_info(known_languages, "pt-XX", "Portuguese (XX)", "Português (XX)")

    add_language_script.main()

    assert "pt-XX" in [record["id"] for record in json.loads(path.read_text(encoding="utf-8"))["records"]]
