# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
from collections import OrderedDict

import pytest

_script = importlib.util.spec_from_file_location("generate_from_specs", os.path.join(os.path.dirname(__file__), "..", "scripts", "generate_from_specs.py"))
generate_from_specs = importlib.util.module_from_spec(_script)
_script.loader.exec_module(generate_from_specs)


def spec(**overrides):
    base = {
        "namedtuple": {"name": "Format", "fields": ["id", "mimetype"], "getter": "getformat"},
        "records": [
            {
                "constant": "MP4",
                "label": "MP4 Video",
                "field_constants": ["mimetype"],
                "id": "mp4",
                "mimetype": "video/mp4",
            },
        ],
        "choices_order": ["MP4"],
    }
    base.update(overrides)
    return base


def assert_spec_raises(tmp_path, invalid_spec):
    output_file = str(tmp_path / "formats.py")
    with pytest.raises(ValueError):
        generate_from_specs.write_namedtuple_python_file(output_file, "FileFormats", invalid_spec)
    assert not os.path.exists(output_file)


def mp4_record(**overrides):
    record = spec()["records"][0].copy()
    record.update(overrides)
    return record


def test_constant_shadowing_record_constant_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(constants={"MP4": "avi"}))


def test_constant_shadowing_field_constant_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(constants={"MP4_MIMETYPE": "video/avi"}))


def test_field_constant_shadowing_record_constant_raises(tmp_path):
    records = [
        mp4_record(constant="MP4_MIMETYPE", id="a", field_constants=[]),
        mp4_record(id="mp4"),
    ]
    assert_spec_raises(tmp_path, spec(records=records, choices_order=["MP4_MIMETYPE", "MP4"]))


def test_duplicate_record_constant_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(records=[mp4_record(), mp4_record(id="mp4b")]))


def test_duplicate_record_id_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(records=[mp4_record(), mp4_record(constant="MP4B")]))


def test_choices_order_with_undefined_record_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(choices_order=["MP4", "NOPE"]))


def test_choices_order_omitting_record_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(records=[mp4_record(), mp4_record(constant="WEBM", id="webm")]))


def test_choices_order_repeating_record_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(choices_order=["MP4", "MP4"]))


@pytest.mark.parametrize("key", ["tuples", "lists"])
def test_sequence_with_undefined_constant_raises(tmp_path, key):
    assert_spec_raises(tmp_path, spec(**{key: {"VIDEO": ["MP4", "AVI"]}}))


@pytest.mark.parametrize("key", ["tuples", "lists"])
def test_sequence_repeating_constant_raises(tmp_path, key):
    assert_spec_raises(tmp_path, spec(**{key: {"VIDEO": ["MP4", "MP4"]}}))


@pytest.mark.parametrize("key", ["tuples", "lists"])
def test_empty_sequence_raises(tmp_path, key):
    assert_spec_raises(tmp_path, spec(**{key: {"VIDEO": []}}))


def test_mapping_with_undefined_constant_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(mappings={"MAPPING": {"AVI": ["avi"]}}))


def test_mapping_key_under_two_constants_raises(tmp_path):
    mappings = {"MAPPING": {"MP4": ["a"], "AVI": ["a"]}}
    assert_spec_raises(tmp_path, spec(constants={"AVI": "avi"}, mappings=mappings))


def test_mapping_name_already_defined_raises(tmp_path):
    (tmp_path / "valid").mkdir()
    sequences = {"tuples": {"VIDEO": ["MP4"]}, "lists": {"ORDER": ["MP4"]}}
    names = set(write_and_exec(tmp_path / "valid", spec(**sequences))) - {"__builtins__"}
    for mapping_name in names | {"default"}:
        assert_spec_raises(tmp_path, spec(mappings={mapping_name: {"MP4": ["a"]}}, **sequences))


def test_mapping_keys_not_a_list_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(mappings={"MAPPING": {"MP4": "mp4"}}))


def test_record_missing_field_raises(tmp_path):
    record = mp4_record()
    del record["mimetype"]
    assert_spec_raises(tmp_path, spec(records=[record]))


def test_constant_field_not_in_fields_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(namedtuple=dict(spec()["namedtuple"], constant_field="label")))


def test_constant_field_repeated_value_raises(tmp_path):
    records = [mp4_record(field_constants=[]), mp4_record(constant="M4V", id="m4v", field_constants=[])]
    assert_spec_raises(
        tmp_path,
        spec(
            namedtuple=dict(spec()["namedtuple"], constant_field="mimetype"),
            records=records,
            choices_order=["MP4", "M4V"],
        ),
    )


def test_namedtuple_field_constants_missing_field_raises(tmp_path):
    record = mp4_record()
    del record["label"]
    namedtuple = dict(spec()["namedtuple"], field_constants={"label": "READABLE"})
    assert_spec_raises(tmp_path, spec(namedtuple=namedtuple, records=[record], choices_order=[]))


def test_record_constant_shadowing_namedtuple_field_constant_raises(tmp_path):
    namedtuple = dict(spec()["namedtuple"], field_constants={"label": "READABLE"})
    records = [mp4_record(constant="MP4_READABLE", id="a", field_constants=[]), mp4_record()]
    assert_spec_raises(tmp_path, spec(namedtuple=namedtuple, records=records, choices_order=["MP4_READABLE", "MP4"]))


def test_sequence_name_already_defined_raises(tmp_path):
    (tmp_path / "valid").mkdir()
    names = set(write_and_exec(tmp_path / "valid", spec())) - {"__builtins__"}
    for sequence_name in names | {"default"}:
        for key in ("tuples", "lists"):
            assert_spec_raises(tmp_path, spec(**{key: {sequence_name: ["MP4"]}}))


def test_tuple_and_list_with_same_name_raises(tmp_path):
    assert_spec_raises(tmp_path, spec(tuples={"VIDEO": ["MP4"]}, lists={"VIDEO": ["MP4"]}))


def write_and_exec(tmp_path, valid_spec):
    output_file = str(tmp_path / "formats.py")
    generate_from_specs.write_namedtuple_python_file(output_file, "FileFormats", valid_spec)
    return exec_file(output_file)


def exec_file(output_file):
    namespace = {}
    with io.open(output_file, encoding="utf-8") as f:
        exec(f.read(), namespace)
    return namespace


def test_tuple_with_defined_constants_is_written(tmp_path):
    namespace = write_and_exec(tmp_path, spec(constants={"AVI": "avi"}, tuples={"VIDEO": ["MP4", "AVI"]}))
    assert namespace["VIDEO"] == ("mp4", "avi")


def test_list_with_defined_constants_is_written(tmp_path):
    namespace = write_and_exec(tmp_path, spec(constants={"AVI": "avi"}, lists={"ORDER": ["MP4", "AVI"]}))
    assert namespace["ORDER"] == ["mp4", "avi"]


def test_mapping_maps_keys_to_constant_values(tmp_path):
    namespace = write_and_exec(tmp_path, spec(constants={"AVI": "avi"}, mappings={"MAPPING": {"MP4": ["a", "b"], "AVI": ["c"]}}))
    assert namespace["MAPPING"] == {"a": "mp4", "b": "mp4", "c": "avi"}


def test_generate_list_yields_records(tmp_path):
    namespace = write_and_exec(tmp_path, spec())
    records = list(namespace["generate_list"]({"webm": {"mimetype": "video/webm"}}))
    assert records == [namespace["Format"](id="webm", mimetype="video/webm")]


def test_spec_without_choices_order_omits_choices(tmp_path):
    valid_spec = spec()
    del valid_spec["choices_order"]
    namespace = write_and_exec(tmp_path, valid_spec)
    assert "choices" not in namespace
    assert namespace["FORMATLIST"] == [namespace["Format"](id="mp4", mimetype="video/mp4")]


def test_spec_without_getter_omits_getter(tmp_path):
    valid_spec = spec(namedtuple={"name": "Format", "fields": ["id", "mimetype"]})
    namespace = write_and_exec(tmp_path, valid_spec)
    assert "getformat" not in namespace
    assert namespace["FORMATLIST"] == [namespace["Format"](id="mp4", mimetype="video/mp4")]


def test_constant_field_sets_record_constant_value(tmp_path):
    namespace = write_and_exec(tmp_path, spec(namedtuple=dict(spec()["namedtuple"], constant_field="mimetype")))
    assert namespace["MP4"] == "video/mp4"


def test_namedtuple_field_constants_set_suffixed_constants(tmp_path):
    namespace = write_and_exec(tmp_path, spec(namedtuple=dict(spec()["namedtuple"], field_constants={"label": "READABLE"})))
    assert namespace["MP4_READABLE"] == "MP4 Video"


ASCII_LOCALE_SCRIPT = """
import importlib.util
import sys

_script = importlib.util.spec_from_file_location("generate_from_specs", sys.argv[1])
generate_from_specs = importlib.util.module_from_spec(_script)
_script.loader.exec_module(generate_from_specs)
specs = generate_from_specs.read_constants_specs(sys.argv[2])
generate_from_specs.write_namedtuple_python_file(sys.argv[3], "FileFormats", specs["FileFormats"])
"""


def test_non_ascii_specs_round_trip_under_ascii_locale(tmp_path):
    value = "vidéo/mp4 – 视频"
    valid_spec = spec(records=[mp4_record(mimetype=value)])
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    with io.open(str(spec_dir / "constants-file_formats.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(valid_spec, ensure_ascii=False))
    output_file = str(tmp_path / "formats.py")
    env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
    subprocess.check_output([sys.executable, "-c", ASCII_LOCALE_SCRIPT, generate_from_specs.__file__, str(spec_dir), output_file], env=env)
    assert exec_file(output_file)["FORMATLIST"][0].mimetype == value


def import_js(tmp_path, valid_spec, imports, value):
    output_file = tmp_path / "Formats.mjs"
    generate_from_specs.write_namedtuple_js_file(str(output_file), "FileFormats", valid_spec)
    script = "import {} from {!r}; console.log(JSON.stringify({}));".format(imports, output_file.as_uri(), value)
    output = subprocess.check_output(["node", "--input-type=module", "-e", script])
    return json.loads(output.decode("utf-8"), object_pairs_hook=OrderedDict)


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_js_exports_constants_and_records(tmp_path):
    constants, records = import_js(tmp_path, spec(constants={"AVI": "avi"}), "constants, { FORMATLIST }", "[constants, FORMATLIST]")
    assert list(constants.items()) == [("MP4", "mp4"), ("MP4_MIMETYPE", "video/mp4"), ("AVI", "avi")]
    assert records == [{"id": "mp4", "mimetype": "video/mp4"}]


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_js_exports_mappings(tmp_path):
    valid_spec = spec(constants={"AVI": "avi"}, mappings={"MAPPING": {"MP4": ["a", "b"], "AVI": ["c-d"]}})
    assert import_js(tmp_path, valid_spec, "{ MAPPING }", "MAPPING") == {"a": "mp4", "b": "mp4", "c-d": "avi"}
