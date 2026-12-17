# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import io
import json
import os

import pytest

from le_utils.constants import languages

PINNED_LOOKUPS_PATH = os.path.join(os.path.dirname(__file__), "pinned_language_lookups.json")

with io.open(PINNED_LOOKUPS_PATH, encoding="utf-8") as f:
    PINNED_LOOKUPS = json.load(f)


@pytest.mark.parametrize("function_name", sorted(PINNED_LOOKUPS))
def test_lookups_match_pinned_codes(function_name):
    lookup = getattr(languages, function_name)
    mismatches = {}
    for query, code in PINNED_LOOKUPS[function_name].items():
        lang = lookup(query)
        actual = lang.code if lang is not None else None
        if actual != code:
            mismatches[query] = (code, actual)
    assert mismatches == {}


# getlang ==> Internal representation code lookup
################################################################################


def test_known_codes():
    lang_obj = languages.getlang("en")
    assert lang_obj is not None, "English not found"
    assert lang_obj.name == "English", "Wrong name"
    assert lang_obj.native_name == "English", "Wrong native_name"

    lang_obj = languages.getlang("pt-BR")
    assert lang_obj is not None, "Brazilian Portuguese not found"
    assert lang_obj.name == "Portuguese, Brazil", "Wrong name"
    assert lang_obj.native_name == "Português (Brasil)", "Wrong native_name"

    lang_obj = languages.getlang("zul")
    assert lang_obj is not None, "Zulu not found"
    assert lang_obj.name == "Zulu", "Wrong name"
    assert lang_obj.native_name == "isiZulu", "Wrong native_name"


def test_alternative_names_are_split_into_lists():
    lang_obj = languages.getlang("nv")
    assert lang_obj.name == "Navajo"
    assert lang_obj.alt_names == ["Navaho"]
    assert lang_obj.native_name == "Diné bizaad"
    assert lang_obj.alt_native_names == ["Dinékʼehǰí"]


@pytest.mark.parametrize("deprecated,preferred", sorted(languages.DEPRECATED_CODES.items()))
def test_deprecated_code_returns_preferred_record(deprecated, preferred):
    assert languages.getlang(deprecated).code == preferred
    assert languages.getlang(preferred).code == preferred


def test_unknown_code():
    lang_obj = languages.getlang("unknownd-code")
    assert lang_obj is None, "Unknown lang code returned non-None"


# getlang_by_name ==> Lookup by Language object by name
################################################################################


def test_known_names():
    lang_obj = languages.getlang_by_name("English")
    assert lang_obj is not None, "English not found"
    assert lang_obj.code == "en", "Wrong code"
    assert lang_obj.name == "English", "Wrong name"
    assert lang_obj.native_name == "English", "Wrong native_name"

    lang_obj = languages.getlang_by_name("Zulu")
    assert lang_obj is not None, "Zulu not found"
    assert lang_obj.code == "zul", "Wrong internal repr. code"
    assert lang_obj.name == "Zulu", "Wrong name"
    assert lang_obj.native_name == "isiZulu", "Wrong native_name"

    # NOTE: Currently only support full-name matching so would have to lookup by
    #       "name, country" to get local language version
    lang_obj = languages.getlang_by_name("Portuguese, Brazil")
    assert lang_obj is not None, "Brazilian Portuguese not found"
    assert lang_obj.code == "pt-BR", "Wrong internal repr. code"
    assert lang_obj.name == "Portuguese, Brazil", "Wrong name"
    assert lang_obj.native_name == "Português (Brasil)", "Wrong native_name"

    # NOTE: Currently only support full match lookups where multiple language
    #       specified spearated by semicolons, e.g. "Scottish Gaelic; Gaelic"
    lang_obj = languages.getlang_by_name("Scottish Gaelic; Gaelic")
    assert lang_obj is not None, "Scottish Gaelic; Gaelic not found"
    assert lang_obj.code == "gd", "Wrong internal repr. code"
    assert lang_obj.name == "Scottish Gaelic", "Wrong name"
    assert lang_obj.alt_names == ["Gaelic"], "Wrong alt_names"
    assert lang_obj.native_name == "Gàidhlig", "Wrong native_name"


@pytest.mark.parametrize("deprecated,preferred", sorted(languages.DEPRECATED_CODES.items()))
def test_deprecated_record_names_return_preferred_code(deprecated, preferred):
    lang = next(lang for lang in languages.LANGUAGELIST if lang.code == deprecated)
    resolved = {("name", name): languages.getlang_by_name(name).code for name in [lang.name] + lang.alt_names}
    resolved.update({("native_name", name): languages.getlang_by_native_name(name).code for name in [lang.native_name] + lang.alt_native_names})
    assert resolved == {key: preferred for key in resolved}


TED_LANGUAGES = [
    ("中文 (简体)", "Chinese, Simplified"),
    ("中文 (繁體)", "Chinese, Traditional"),
    ("Hrvatski", "Croatian"),
    ("български", "Bulgarian"),
    ("日本語", "Japanese"),
    ("한국어", "Korean"),
    ("کوردی", "Kurdish"),
    ("فارسى", "Persian"),
    ("Polski", "Polish"),
    ("Português de Portugal", "Portuguese"),
    ("Português brasileiro", "Portuguese, Brazilian"),
    ("Română", "Romanian"),
    ("Русский", "Russian"),
    ("Српски, Srpski", "Serbian"),
    ("Slovenčina", "Slovak"),
    ("Español", "Spanish"),
    ("Türkçe", "Turkish"),
    ("Tiếng Việt", "Vietnamese"),
]


@pytest.mark.parametrize("native_name,name", TED_LANGUAGES)
def test_ted_native_and_english_names_resolve_to_one_code(native_name, name):
    by_name = languages.getlang_by_name(name)
    by_native_name = languages.getlang_by_native_name(native_name)
    assert by_name is not None
    assert by_native_name is not None
    assert by_native_name.code == by_name.code


def test_unknown_name():
    lang_obj = languages.getlang_by_name("UnknoenLanguage")
    assert lang_obj is None, "UnknoenLanguage name returned non-None"


def test_language_names_with_modifier_in_bracket():
    # try to match based on language name (stuff before subcode in brackets)
    lang_obj = languages.getlang_by_name("Swahili (macrolanguage)")
    assert lang_obj is not None, "Swahili not found"
    assert lang_obj.code == "swa", "Wrong internal repr. code"
    assert lang_obj.name == "Swahili", "Wrong name"
    assert lang_obj.native_name == "Kiswahili", "Wrong native_name"
    #
    lang_obj = languages.getlang_by_name("Sanskrit (Saṁskṛta)")
    assert lang_obj is not None, "Sanskrit not found"
    assert lang_obj.code == "sa", "Wrong internal repr. code"
    assert lang_obj.name == "Sanskrit (Saṁskṛta)", "Wrong name"
    assert lang_obj.native_name == "संस्कृतम्", "Wrong native_name"


def test_language_names_with_modifier_after_comma():
    # try to match based on language name (stuff before the comma)
    lang_obj = languages.getlang_by_name("Arabic, Tunisian")
    assert lang_obj is not None, "Arabic fallback not found"
    assert lang_obj.code == "ar", "Wrong internal repr. code"
    assert lang_obj.name == "Arabic", "Wrong name"


def test_list_like_language_names():
    lang_obj = languages.getlang_by_name("Scottish Gaelic")
    assert lang_obj is not None, "Scottish Gaelic; Gaelic not found"
    assert lang_obj.code == "gd", "Wrong internal repr. code"
    assert lang_obj.name == "Scottish Gaelic", "Wrong name"
    assert lang_obj.alt_names == ["Gaelic"], "Wrong alt_names"
    assert lang_obj.native_name == "Gàidhlig", "Wrong native_name"

    lang_obj = languages.getlang_by_name("Gaelic")
    assert lang_obj is not None, "Scottish Gaelic; Gaelic not found"
    assert lang_obj.code == "gd", "Wrong internal repr. code"
    assert lang_obj.name == "Scottish Gaelic", "Wrong name"
    assert lang_obj.alt_names == ["Gaelic"], "Wrong alt_names"
    assert lang_obj.native_name == "Gàidhlig", "Wrong native_name"


# getlang_by_native_name ==> Lookup by Language object by native_name
################################################################################


def test_known_native_names():
    lang_obj = languages.getlang_by_native_name("English")
    assert lang_obj is not None, "English not found"
    assert lang_obj.code == "en", "Wrong code"
    assert lang_obj.name == "English", "Wrong name"
    assert lang_obj.native_name == "English", "Wrong native_name"

    lang_obj = languages.getlang_by_native_name("isiZulu")
    assert lang_obj is not None, "Zulu not found"
    assert lang_obj.code == "zul", "Wrong internal repr. code"
    assert lang_obj.name == "Zulu", "Wrong name"
    assert lang_obj.native_name == "isiZulu", "Wrong native_name"

    # NOTE: Currently only support full-name matching so would have to lookup by
    #       "name, country" to get local language version
    lang_obj = languages.getlang_by_native_name("Português")
    assert lang_obj is not None, "Portuguese not found"
    assert lang_obj.code == "pt", "Wrong internal repr. code"
    assert lang_obj.name == "Portuguese", "Wrong name"
    assert lang_obj.native_name == "Português", "Wrong native_name"

    # NOTE: Currently only support full match lookups where multiple language
    #       specified spearated by semicolons, e.g. "Scottish Gaelic; Gaelic"
    lang_obj = languages.getlang_by_native_name("Gàidhlig")
    assert lang_obj is not None, "Scottish Gaelic; Gaelic not found"
    assert lang_obj.code == "gd", "Wrong internal repr. code"
    assert lang_obj.name == "Scottish Gaelic", "Wrong name"
    assert lang_obj.alt_names == ["Gaelic"], "Wrong alt_names"
    assert lang_obj.native_name == "Gàidhlig", "Wrong native_name"


def test_unknown_native_language():
    lang_obj = languages.getlang_by_native_name("UnknoenNativeLanguage")
    assert lang_obj is None, "query for natove_name UnknoenNativeLanguage returned non-None"


def test_language_native_names_with_modifier_in_bracket():
    # try to match based on language name (stuff before subcode in brackets)
    lang_obj = languages.getlang_by_native_name("日本語")
    assert lang_obj is not None, "Japanese not found"
    assert lang_obj.code == "ja", "Wrong internal repr. code"
    assert lang_obj.name == "Japanese", "Wrong name"
    assert lang_obj.native_name == "日本語 (にほんご／にっぽんご)", "Wrong native_name"
    #
    lang_obj = languages.getlang_by_native_name("한국어")
    assert lang_obj is not None, "Korean not found"
    assert lang_obj.code == "ko", "Wrong internal repr. code"
    assert lang_obj.name == "Korean", "Wrong name"
    assert lang_obj.native_name == "한국어 (韓國語)", "Wrong native_name"
    assert lang_obj.alt_native_names == ["조선말 (朝鮮語)"], "Wrong alt_native_names"
    #
    lang_obj = languages.getlang_by_native_name("조선말")
    assert lang_obj is not None, "Korean not found"
    assert lang_obj.code == "ko", "Wrong internal repr. code"
    assert lang_obj.name == "Korean", "Wrong name"
    assert lang_obj.native_name == "한국어 (韓國語)", "Wrong native_name"
    assert lang_obj.alt_native_names == ["조선말 (朝鮮語)"], "Wrong alt_native_names"


def test_list_like_language_native_names():
    lang_obj = languages.getlang_by_native_name("Iñupiaq")
    assert lang_obj is not None, "Inupiaq not found"
    assert lang_obj.code == "ik", "Wrong internal repr. code"
    assert lang_obj.name == "Inupiaq", "Wrong name"
    assert lang_obj.native_name == "Iñupiaq", "Wrong native_name"
    assert lang_obj.alt_native_names == ["Iñupiatun"], "Wrong alt_native_names"
    #
    lang_obj = languages.getlang_by_native_name("Iñupiatun")
    assert lang_obj is not None, "Inupiaq not found"
    assert lang_obj.code == "ik", "Wrong internal repr. code"
    assert lang_obj.name == "Inupiaq", "Wrong name"
    assert lang_obj.native_name == "Iñupiaq", "Wrong native_name"
    assert lang_obj.alt_native_names == ["Iñupiatun"], "Wrong alt_native_names"


@pytest.fixture
def african_languages_list():
    return [
        "Sesotho",
        "isiXhosa",
        "isiZulu",
        "isiNdebele",
        "Setswana",
        "Siswati",
        "Xitsonga",
        "Sepedi",
        "Tshivenda",
    ]


def test_african_languages(african_languages_list):
    missing_names = []
    for native_name in african_languages_list:
        lang_obj = languages.getlang_by_native_name(native_name)
        if lang_obj is None:
            missing_names.append(native_name)
    assert missing_names == [], "Languages with native_names missing: " + str(missing_names)


def test_language_text_direction():
    """Language objects should expose a text_direction field derived from JSON."""
    # RTL languages
    for code in [
        "ar",
        "arq",
        "dv",
        "he",
        "fa",
        "ps",
        "ur",
        "yi",
        "prs",
        "bcc",
        "brh",
        "ks",
        "pbu",
        "pnb",
        "sd",
        "ug",
        "ur-PK",
    ]:
        lang = languages.getlang(code)
        assert lang is not None, f"{code} should exist"
        assert lang.text_direction == languages.RTL_LANGUAGE, f"{code} should be RTL"
        assert languages.getlang_direction(code) == languages.RTL_LANGUAGE

    # LTR languages
    for code in ["en", "fr", "es"]:
        lang = languages.getlang(code)
        assert lang is not None, f"{code} should exist"
        assert lang.text_direction == languages.LTR_LANGUAGE, f"{code} should be LTR"
        assert languages.getlang_direction(code) == languages.LTR_LANGUAGE
