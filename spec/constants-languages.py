LANGUAGE_DIRECTIONS = (
    (LTR_LANGUAGE, "Left to Right"),
    (RTL_LANGUAGE, "Right to Left"),
)


def generate_list(constantlist):
    for code, lang in constantlist.items():
        parts = code.split("-", maxsplit=1)
        lang["primary_code"] = parts[0]
        lang["subcode"] = None if len(parts) == 1 else parts[1]
        lang["text_direction"] = RTL_LANGUAGE if lang.pop("rtl", False) else LTR_LANGUAGE
        lang.setdefault("alt_names", [])
        lang.setdefault("alt_native_names", [])

        yield Language(**lang)


def _iget(key, lookup_dict):
    """
    Case-insensitive search for `key` within keys of `lookup_dict`.
    """
    for k, v in lookup_dict.items():
        if k.lower() == key.lower():
            return v
    return None


_LANGLOOKUP = {l.code: l for l in LANGUAGELIST}


def getlang(code, default=None):
    """
    Try to lookup a Language object for `code` in internal representation defined
    in spec/constants-languages.json.
    Returns the record of the preferred code for a key of DEPRECATED_CODES,
    or None if lookup by internal representation fails.
    """
    return _LANGLOOKUP.get(DEPRECATED_CODES.get(code, code))
    # should this be   return _LANGLOOKUP.get(DEPRECATED_CODES.get(code, code)) or _LANGLOOKUP[default]  ???


# NOTES ON INTERNAL REPRESENTATION FOR LANGUAGE CODES
################################################################################
# Each language record in `spec/constants-languages.json` is complex:
#       {
# 1.     "id": "<code>",
# 2.     "native_name": "NativeName",
#        "primary_code": "<code before its first '-'>",
#        "subcode": "<code after its first '-'>" or null,
# 3.     "name": "EnglishName, variant",
#        "text_direction": "ltr" or "rtl",
# 4.     "alt_names": ["AlternativeName"],
# 5.     "alt_native_names": ["AlternativeNativeName"]
#       }
#
# 1. <code> can be two letter code, three letter code, or <code>-<locale> string
# 2. `native_name` is the language's name in that language
# 3. `name` is the English name; some names have a ","-separated variant, e.g., "Spanish, Spain"
# 4. and 5. hold any other names for the language
#
# The following lookup tables also accept the former joined names, `name` and
# `alt_names` joined with "; " and `native_name` and `alt_native_names` with ", ",
# and each name without its ","-variant or bracketed modifier
################################################################################


def _simplify(name):
    return name.split(",")[0].split("(")[0].strip()


def _name_lookup(names, separator):
    preferred = set(DEPRECATED_CODES.values())
    lookup = {}
    for lang in sorted(LANGUAGELIST, key=lambda lang: lang.code in preferred):
        lookup[separator.join(names(lang))] = lang
    for lang in list(lookup.values()):
        for name in names(lang):
            lookup.setdefault(name, lang)
            lookup.setdefault(_simplify(name), lang)
    return {key: getlang(lang.code) for key, lang in lookup.items()}


_LANGUAGE_NAME_LOOKUP = _name_lookup(lambda lang: [lang.name] + lang.alt_names, "; ")
_LANGUAGE_NATIVE_NAME_LOOKUP = _name_lookup(lambda lang: [lang.native_name] + lang.alt_native_names, ", ")


def _getlang_from(lookup, name):
    simple = _simplify(name)
    return _iget(name, lookup) or lookup.get(simple) or _iget(simple, lookup)


def getlang_by_name(name):
    """
    Try to lookup a Language object by name, e.g. 'English', in internal language list.
    Returns None if lookup by language name fails in spec/constants-languages.json.
    """
    return _getlang_from(_LANGUAGE_NAME_LOOKUP, name)


def getlang_by_native_name(native_name):
    """
    Try to lookup a Language object by native_name, e.g. 'English', in internal language list.
    Returns None if lookup by language name fails in spec/constants-languages.json.
    """
    return _getlang_from(_LANGUAGE_NATIVE_NAME_LOOKUP, native_name)


def getlang_direction(code):
    lang = getlang(code)
    if lang is not None:
        return lang.text_direction
    return LTR_LANGUAGE
