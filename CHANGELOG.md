Release History
===============

Unreleased
----------
  - `embed_content_request` schema accepts preset `kpub`
  - `learning_objectives` schema accepts an optional `exercise_objectives` property, mapping exercise node IDs to question IDs (32-hex or QTI item ids) to learning objective IDs
  - `file_formats` mimetype `vtt`: `.vtt` → `text/vtt`
  - `file_formats` mimetype `mp3`: `.mp3` → `audio/mpeg`
  - `file_formats` mimetype `zip`: `.zip` → `application/zip`
  - `file_formats` mimetype `svg`: `image/svg` → `image/svg+xml`
  - `file_formats` mimetype `h5p`: `.h5p` → `application/h5p+zip`
  - `file_formats` mimetype `zim`: `.zim` → `application/x-openzim`
  - `file_formats` mimetype `graphie`: `.graphie` → `application/x-graphie`
  - `file_formats.getformat(id, default)` returns `default` for an unknown `id`
  - Removed `resources/formatlookup.json`; use `file_formats.FORMATLIST`
  - Added `kolibri-constants/FileFormats`
  - Removed `resources/licenselookup.json`; use `licenses.LICENSELIST`
  - Added `kolibri-constants/Licenses`
  - `licenses.generate_list` no longer casts ids to `int` or fills `description`
  - `archive.contents_sha256` reads members in stored order
  - Removed `resources/kindlookup.json`; use `content_kinds.KINDLIST`
  - Added `kolibri-constants/ContentKinds`
  - Removed `resources/presetlookup.json`; use `format_presets.PRESETLIST`
  - Added `kolibri-constants/FormatPresets`
  - Added `kolibri-constants/Languages`
  - Removed `resources/languagelookup.json`; use `languages.LANGUAGELIST`
  - `languages.generate_list` still takes the old code-keyed dict
  - `languages` no longer sets the `le_utils` logger to INFO on import
  - Added `format_presets.QTI_V2` (`qti_v2`)
  - Added `format_presets.PERSEUS_ARTICLE` (`perseus_article`)
  - Added `format_presets.LESSON_PLAN` (`lesson_plan`)
  - Added `exercises.SPACED_PRACTICE` (`spaced_practice`), included in `exercises.MASTERY_MODELS`
  - Added `exercises.RESOURCE_MASTERY_MODELS`, the ids of the mastery models a single resource can use
  - Added `languages.Language` fields `alt_names` and `alt_native_names`
  - Added `languages.DEPRECATED_CODES`
  - Added `DEPRECATED_CODES` to `kolibri-constants/Languages`
  - `languages.getlang` returns the record of the preferred code for a key of `languages.DEPRECATED_CODES`, e.g. `getlang("sw").code` is `swa`
  - `languages.getlang_by_name` and `getlang_by_native_name` never return a code in `languages.DEPRECATED_CODES`
  - `languages.getlang_by_name("Southern Sotho")` and `getlang_by_native_name("Sesotho")` return `sot`, not `st`
  - `languages.getlang_by_name("Igbo")` returns `ibo`, not `ig`
  - `languages.getlang_by_name("Lingala")` returns `lin`, not `ln`
  - `languages.getlang_by_name("Fula")` returns `ful`, not `ff`
  - `languages.getlang_by_native_name("Malagasy fiteny")` returns `mlg`, not `mg`
  - `languages.getlang_by_native_name("Fulfulde")` returns `ful`, not `fuv`
  - `languages.Language` is no longer hashable
  - `languages.Language.name` and `native_name` hold one name; alternatives moved to `alt_names` and `alt_native_names`
  - `languages.getlang_by_name` and `getlang_by_native_name` still accept the former joined names
  - `languages.getlang_by_native_name` no longer accepts `ie`'s former "Originally called Occidental; then Interlingue after WWII" or `sd`'s former "سنڌي، سندھی‎"; use "Interlingue", "Occidental", "سنڌي" or "سندھی‎"
  - `languages.getlang_by_native_name("Español (España)")` returns `es-ES`, not `es`
  - `languages.getlang_by_name("Chinese, Simplified")` and `getlang_by_native_name("中文 (简体)")` return `zh-Hans`, not `zh`
  - `languages.getlang_by_name("Chinese, Traditional")` and `getlang_by_native_name("中文 (繁體)")` return `zh-Hant`, not `zh`
  - `languages.getlang_by_name("Portuguese, Brazilian")` returns `pt-BR`, not `pt`
  - `languages.getlang_by_native_name` now accepts "Português brasileiro" (`pt-BR`), "Português de Portugal" (`pt`), "български" (`bg`), "فارسى" (`fa`), "Русский" (`ru`), "Српски" and "Srpski" (`sr`), and "کوردی" (`ku`)
  - `languages.Language.first_native_name` equals `native_name`
  - Added Tetun (`tet`)
  - `mastery_criteria` `pre_post_test` lists and `learning_objectives` `assessment_objectives` keys accept QTI item ids, e.g. `KEjRWeJCrze8SNFZ4kKvN7w`


0.2.17 Apr 13, 2026
-------------------
  - Added library enum constants (KOLIBRI, COMMUNITY) for identifying channel library membership


0.1.33 Oct 5, 2021
-------------------
  - Added new labelslookup.json constants
  - Added labelstemplatelookup.json and idforlabels.py
  - Added build-label target for Makefile release


0.1.22 Oct 3, 2019
-------------------
  - Added `zh-Hant` language code and updated tests
  - Added Marwari and Bhojpuri langauge codes


0.1.20 Aug 16, 2019
-------------------
  - Added `m4v` to the list of convertible video formats
  - Added constants for `h5p` content type


0.1.19 Jun 10, 2019
-------------------
  - Added additional formats for other caption file types that are convertible by `pycaption`:
    - DFXP
    - SAMI
    - SCC
    - TTML


0.1.18 May 14, 2019
-------------------
  - Fixed `document_thumbnail.order` so previews default to the document instead of the thumbnail


0.1.17 Apr 24, 2019
-------------------
  - Added necessary constants for Slideshows:
    - New content kind added: `slideshow`
    - New format presets added:
      - `slideshow_image`: represents a node-file association of the individual slideshow images part of the slideshow content node
      - `slideshow_thumbnail`: the thumbnail for content nodes of kind=slideshow
      - `slideshow_manifest` (allowed_formats: `.json`) :
          the json manifest file for the slideshow generated during `exportchannel` for Kolibri consumption.
          This file will contain json of slideshow data computer from the studio DB
          (contents=association info `studio.models.ContentNode` --fk-- `studio.models.SlideshowSlide`)


0.1.15 Nov 29, 2018
-------------------
  - Added the following language codes:
    - ach = Acholi
    - fuv = Fulfulde Mbororo
    - xog = Soga
    - tuv = Turkana
    - lwg = Oluwanga
    - nyn = Nyankore
    - myx = Masaaba



0.1.14 Nov 7, 2018
------------------
  - Duplicated python constants/ definitions as json files under resources/ (for easier integration with frontend)
  - Added tests to make sure python constants are in sync with json constants
  - Implemented first_native_name helper (used to set channel names in chefs)
  - Added list-like `convertible_formats` attribute for all presets
  - Added  `html5_dependency` and `video_dependency` presets
  - Updated constant mapping with epub -- The EPUB preset is used with document content type
  - Added the following language codes:
     - und = Undefined
     - mul = Multiple languages
     - arq = Algerian; Darja
     - lkt = Lakhota; Lakotiyapi; Teton
     - hdy = Hadiyya; Hadiya; Adea; Adiya; Hadia
     - sid = Sidamo; Sidaamu afii; Sidaama; Sidama
     - wal = Wolaytta; Borodda; Uba; Ometo


0.1.6 Mar 13, 2018
------------------
  - Added file format constants for ePub
  - Added RTL language lookup table in le_utils.constants.languages.RTL_LANG_CODES
  - Added the following language codes:
     - be-tarask = Belarusian
     - hrx = Hunsrik
     - lua = Luba-Kasai
     - pms = Piedmontese
     - sco = Scots
     - rue = Rusyn

0.1.5 Jan 11, 2018
------------------
  - Handle non-standard code `iw` for Hebrew used by YouTube API
  - Better classification of traditional and simplified Chinese scripts
  - Added basic README

0.1.4 Nov 22, 2017
------------------
  - Define constants for all file types
  - fix wrong default Spanish lookup by name
  - Added Sepedi and missing Tshivenda as discussed in previous PR

0.1.3 Oct 13, 2017
------------------
  - Implemented getlang_by_native_name for easier lookups

0.1.0 Aug 31, 2017
------------------
  - Language lookup helper functions
  - changed version numbering to use minor versions not patch

0.0.12 Aug 21, 2017
------------------
  - Added proquint

0.0.11 Aug 1, 2017
------------------
  - added language direction constants

0.0.10 Jul 27, 2017
------------------
  - added humanhash support

0.0.9rc24 May 17, 2017
------------------
  - changes to a few mimetypes
