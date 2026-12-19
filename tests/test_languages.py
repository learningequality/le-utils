# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from le_utils.constants import languages

# first_native_name  -- same as native_name
################################################################################


def test_first_native_name():
    # basic native name
    lang_obj = languages.getlang("en")
    assert lang_obj is not None, "English not found"
    assert lang_obj.name == "English", "Wrong name"
    assert lang_obj.native_name == "English", "Wrong native_name"
    assert lang_obj.first_native_name == "English", "Wrong first_native_name"

    # native name with brackets
    lang_obj = languages.getlang("pt-BR")
    assert lang_obj is not None, "Brazilian Portuguese not found"
    assert lang_obj.name == "Portuguese, Brazil", "Wrong name"
    assert lang_obj.native_name == "Português (Brasil)", "Wrong native_name"
    assert lang_obj.first_native_name == "Português (Brasil)", "Wrong native_name"

    # native name with alternatives
    lang_obj = languages.getlang("tt")
    assert lang_obj is not None, "Tatar not found"
    assert lang_obj.name == "Tatar", "Wrong name"
    assert lang_obj.native_name == "татарча", "Wrong native_name"
    assert lang_obj.first_native_name == "татарча", "Wrong first_native_name"

    # native name without alternatives
    lang_obj = languages.getlang("zh")
    assert lang_obj is not None, "Chinese not found"
    assert lang_obj.name == "Chinese", "Wrong name"
    assert lang_obj.native_name == "中文", "Wrong native_name"
    assert lang_obj.first_native_name == "中文", "Wrong first_native_name"


def test_deprecated_codes_map_each_language_listed_under_two_codes_from_its_two_letter_code():
    codes_by_name = {}
    for lang in languages.LANGUAGELIST:
        if not lang.subcode:
            codes_by_name.setdefault(lang.name, set()).add(lang.code)
    duplicated = {frozenset(codes) for codes in codes_by_name.values() if len(codes) > 1}
    assert duplicated == {frozenset(pair) for pair in languages.DEPRECATED_CODES.items()}
    assert all((len(deprecated), len(preferred)) == (2, 3) for deprecated, preferred in languages.DEPRECATED_CODES.items())
