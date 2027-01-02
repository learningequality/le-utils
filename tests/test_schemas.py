# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import contextlib
import uuid

import pytest

from le_utils.constants import completion_criteria
from le_utils.constants import embed_content_request
from le_utils.constants import embed_topics_request
from le_utils.constants import format_presets
from le_utils.constants import languages
from le_utils.constants import learning_objectives
from le_utils.constants import mastery_criteria

try:
    # the jsonschema package for python 3.4 is too old, so if not present, we'll just skip
    import jsonschema
except ImportError:
    jsonschema = None


# create a common decorator to skip tests if jsonschema is not available
skip_if_jsonschema_unavailable = pytest.mark.skipif(jsonschema is None, reason="jsonschema package is unavailable")


HEX_ITEM_ID = "1234567890abcdef1234567890abcdef"
QTI_ITEM_ID = "KEjRWeJCrze8SNFZ4kKvN7w"
WRONG_LENGTH_QTI_ITEM_IDS = [QTI_ITEM_ID[:-1], QTI_ITEM_ID + "A"]


resolver = None
if jsonschema is not None:
    # this is an example of how to include the mastery criteria schema, which is referenced by the
    # completion criteria schema, in the schema resolver so that it validates
    resolver = jsonschema.RefResolver.from_schema(mastery_criteria.SCHEMA)
    resolver.store.update(jsonschema.RefResolver.from_schema(completion_criteria.SCHEMA).store)


def _validate_embed_content_request(data):
    """
    :param data: Dictionary of data to validate
    :raises: jsonschema.ValidationError: When invalid
    """
    jsonschema.validate(instance=data, schema=embed_content_request.SCHEMA)


def _validate_embed_topics_request(data):
    """
    :param data: Dictionary of data to validate
    :raises: jsonschema.ValidationError: When invalid
    """
    jsonschema.validate(instance=data, schema=embed_topics_request.SCHEMA)


def _validate_completion_criteria(data):
    """
    :param data: Dictionary of data to validate
    :raises: jsonschema.ValidationError: When invalid
    """
    jsonschema.validate(instance=data, schema=completion_criteria.SCHEMA, resolver=resolver)


def _load_language_codes():
    codes = [lang.code for lang in languages.LANGUAGELIST]
    assert len(codes) > 0, "LANGUAGELIST should not be empty"
    return codes


def _load_preset_ids():
    ids = [preset.id for preset in format_presets.PRESETLIST]
    assert len(ids) > 0, "PRESETLIST should not be empty"
    return ids


@contextlib.contextmanager
def _assert_not_raises(not_expected):
    try:
        yield
        assert True
    except Exception as e:
        if isinstance(e, not_expected):
            assert e is None
        else:
            raise e


@skip_if_jsonschema_unavailable
def test_completion_criteria__time_model__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_completion_criteria({"model": "time", "threshold": 2, "learner_managed": False})
        _validate_completion_criteria(
            {
                "model": "time",
                "threshold": 1200123,
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__time_model__invalid():
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "time",
                "threshold": {"mastery_model": "not_real"},
                "learner_managed": False,
            }
        )
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "time",
                "threshold": -1,
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__approx_time_model__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_completion_criteria({"model": "approx_time", "threshold": 2, "learner_managed": False})
        _validate_completion_criteria(
            {
                "model": "approx_time",
                "threshold": 1200123,
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__approx_time_model__invalid():
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "approx_time",
                "threshold": {"mastery_model": "not_real"},
                "learner_managed": False,
            }
        )
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "approx_time",
                "threshold": -1,
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__pages_model__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_completion_criteria({"model": "pages", "threshold": 2, "learner_managed": False})
        _validate_completion_criteria(
            {
                "model": "pages",
                "threshold": 1200123,
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__pages_model__percentage__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "pages",
                "threshold": "99%",
            }
        )
        _validate_completion_criteria(
            {
                "model": "pages",
                "threshold": "1%",
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__pages_model__invalid():
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "pages",
                "threshold": {"mastery_model": "not_real"},
                "learner_managed": False,
            }
        )
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "pages",
                "threshold": -1,
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__pages_model__percentage__invalid():
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "pages",
                "threshold": "0%",
                "learner_managed": False,
            }
        )
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "pages",
                "threshold": "101%",
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__mastery_model__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": {"mastery_model": "do_all"},
                "learner_managed": False,
            }
        )
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": {"mastery_model": "m_of_n", "m": 1, "n": 2},
            }
        )
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": {
                    "mastery_model": "pre_post_test",
                    "pre_post_test": {
                        "assessment_item_ids": [
                            uuid.uuid4().hex,
                            uuid.uuid4().hex,
                        ],  # v4 UUID
                        "version_a_item_ids": [uuid.uuid4().hex],  # v4 UUID
                        "version_b_item_ids": [uuid.uuid5(uuid.NAMESPACE_DNS, "test").hex],  # v5 UUID
                    },
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__mastery_model__invalid():
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": {"mastery_model": "m_of_n"},
                "learner_managed": False,
            }
        )
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": {"mastery_model": "do_all", "m": 1},
                "learner_managed": False,
            }
        )
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": {"mastery_model": "not_real"},
                "learner_managed": False,
            }
        )
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": -1,
            }
        )
    # Missing version_b_item_ids
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": {
                    "mastery_model": "pre_post_test",
                    "pre_post_test": {
                        "assessment_item_ids": [uuid.uuid4().hex],  # v4 UUID
                        "version_a_item_ids": [uuid.uuid4().hex],  # v4 UUID
                    },
                },
                "learner_managed": False,
            }
        )
    # Invalid UUIDs
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "mastery",
                "threshold": {
                    "mastery_model": "pre_post_test",
                    "pre_post_test": {
                        "assessment_item_ids": ["not-a-uuid"],
                        "version_a_item_ids": ["not-a-uuid"],
                        "version_b_item_ids": ["not-a-uuid"],
                    },
                },
                "learner_managed": False,
            }
        )


def _completion_criteria_with_pre_post_test(**item_ids):
    pre_post_test = {
        "assessment_item_ids": [HEX_ITEM_ID, QTI_ITEM_ID],
        "version_a_item_ids": [HEX_ITEM_ID, QTI_ITEM_ID],
        "version_b_item_ids": [HEX_ITEM_ID, QTI_ITEM_ID],
    }
    pre_post_test.update(item_ids)
    return {
        "model": "mastery",
        "threshold": {"mastery_model": "pre_post_test", "pre_post_test": pre_post_test},
    }


@skip_if_jsonschema_unavailable
def test_completion_criteria__pre_post_test__qti_item_ids__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_completion_criteria(_completion_criteria_with_pre_post_test())


@skip_if_jsonschema_unavailable
@pytest.mark.parametrize("field", ["assessment_item_ids", "version_a_item_ids", "version_b_item_ids"])
@pytest.mark.parametrize("item_id", WRONG_LENGTH_QTI_ITEM_IDS)
def test_completion_criteria__pre_post_test__qti_item_ids__invalid(field, item_id):
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(_completion_criteria_with_pre_post_test(**{field: [HEX_ITEM_ID, item_id]}))


@skip_if_jsonschema_unavailable
def test_completion_criteria__reference__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_completion_criteria({"model": "reference", "learner_managed": False})
        _validate_completion_criteria(
            {
                "model": "reference",
            }
        )


@skip_if_jsonschema_unavailable
def test_completion_criteria__reference__invalid():
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "reference",
                "threshold": 1,
                "learner_managed": False,
            }
        )
    with pytest.raises(jsonschema.ValidationError):
        _validate_completion_criteria(
            {
                "model": "reference",
                "threshold": {"mastery_model": "do_all"},
                "learner_managed": False,
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__topics__without_ancestors__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_embed_topics_request(
            {
                "topics": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Target topic",
                        "description": "Target description",
                        "language": "en",
                    }
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__topics__with_ancestors__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_embed_topics_request(
            {
                "topics": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Target topic",
                        "description": "Target description",
                        "language": "en",
                        "ancestors": [
                            {
                                "id": str(uuid.uuid4()),
                                "title": "Parent topic",
                                "description": "Parent description",
                                "level": 1,
                            }
                        ],
                    }
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__topics__invalid_id():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_topics_request(
            {
                "topics": [
                    {
                        "id": "123",
                        "channel_id": str(uuid.uuid4()),
                        "title": "Target topic",
                        "description": "Target description",
                        "language": "en",
                    }
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__topics__missing_language():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_topics_request(
            {
                "topics": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Target topic",
                        "description": "Target description",
                    }
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__topics__invalid_channel_id():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_topics_request(
            {
                "topics": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": "123",
                        "title": "Target topic",
                        "description": "Target description",
                        "language": "en",
                    }
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__topics__missing_channel_id():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_topics_request(
            {
                "topics": [
                    {
                        "id": str(uuid.uuid4()),
                        "title": "Target topic",
                        "description": "Target description",
                        "language": "en",
                    }
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__topics__all_language_codes_valid():
    """Every language code in languages.LANGUAGELIST must be accepted by the topics schema.

    Regression test for https://github.com/learningequality/le-utils/issues/209
    where codes like zh-Hans-CN were rejected.
    """
    test_id = str(uuid.uuid4())
    for code in _load_language_codes():
        with _assert_not_raises(jsonschema.ValidationError):
            _validate_embed_topics_request(
                {
                    "topics": [
                        {
                            "id": test_id,
                            "channel_id": test_id,
                            "title": "Test topic",
                            "description": "Test description",
                            "language": code,
                        }
                    ],
                }
            )


@skip_if_jsonschema_unavailable
def test_embed__content__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_embed_content_request(
            {
                "resources": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Resource title",
                        "description": "Resource description",
                        "text": "Resource text",
                        "language": "en",
                        "content_id": str(uuid.uuid4()),
                        "channel_version": 1,
                    },
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__content__valid_with_files():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_embed_content_request(
            {
                "resources": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Resource title",
                        "description": "Resource description",
                        "text": "Resource text",
                        "language": "en",
                        "content_id": str(uuid.uuid4()),
                        "channel_version": 1,
                        "files": [
                            {
                                "url": "http://localhost:8000/media/1234.jpg",
                                "preset": "video_thumbnail",
                            },
                            {
                                "url": "http://localhost:8000/media/1234.zip",
                                "preset": "qti_v2",
                            },
                            {
                                "url": "http://localhost:8000/media/1234.perseus",
                                "preset": "perseus_article",
                            },
                            {
                                "url": "https://storage.cloud.google.com/test.appspot.com/test/test.mp4",
                                "preset": "high_res_video",
                                "language": "en",
                            },
                            {
                                "url": "http://storage.cloud.google.com/test.appspot.com/test/test.mp4",
                                "preset": "high_res_video",
                                "language": "es",
                            },
                        ],
                    },
                ],
                "metadata": {
                    "channel_id": "000",
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__content__invalid_id():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_content_request(
            {
                "resources": [
                    {
                        "id": "123",
                        "channel_id": str(uuid.uuid4()),
                        "title": "Resource title",
                        "description": "Resource description",
                        "text": "Resource text",
                        "language": "en",
                        "content_id": str(uuid.uuid4()),
                    },
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__content__invalid_channel_id():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_content_request(
            {
                "resources": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": "123",
                        "title": "Resource title",
                        "description": "Resource description",
                        "text": "Resource text",
                        "language": "en",
                        "content_id": str(uuid.uuid4()),
                    },
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__content__invalid_content_id():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_content_request(
            {
                "resources": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Resource title",
                        "description": "Resource description",
                        "text": "Resource text",
                        "language": "en",
                        "content_id": "non-uuid",
                    },
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__content__invalid_channel_version():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_content_request(
            {
                "resources": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Resource title",
                        "description": "Resource description",
                        "text": "Resource text",
                        "language": "en",
                        "content_id": str(uuid.uuid4()),
                        "channel_version": "v1",
                    },
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__content__invalid_url_files():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_content_request(
            {
                "resources": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Resource title",
                        "description": "Resource description",
                        "text": "Resource text",
                        "language": "en",
                        "content_id": str(uuid.uuid4()),
                        "files": [
                            {
                                "url": "https://example.com/media/1234.jpg",
                                "preset": "video_thumbnail",
                            },
                        ],
                    },
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__content__invalid_preset_files():
    with pytest.raises(jsonschema.ValidationError):
        _validate_embed_content_request(
            {
                "resources": [
                    {
                        "id": str(uuid.uuid4()),
                        "channel_id": str(uuid.uuid4()),
                        "title": "Resource title",
                        "description": "Resource description",
                        "text": "Resource text",
                        "language": "en",
                        "content_id": str(uuid.uuid4()),
                        "files": [
                            {
                                "url": "http://localhost:8080/media/1234.jpg",
                                "preset": "invalid_preset",
                            },
                        ],
                    },
                ],
                "metadata": {
                    "channel_title": "Channel title",
                    "some_additional_field": "some_random_value",
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_embed__content__all_language_codes_valid():
    """Every language code in languages.LANGUAGELIST must be accepted by the content schema.

    Regression test for https://github.com/learningequality/le-utils/issues/209
    where codes like zh-Hans-CN were rejected.
    """
    test_id = str(uuid.uuid4())
    for code in _load_language_codes():
        with _assert_not_raises(jsonschema.ValidationError):
            _validate_embed_content_request(
                {
                    "resources": [
                        {
                            "id": test_id,
                            "channel_id": test_id,
                            "title": "Resource title",
                            "description": "Resource description",
                            "text": "Resource text",
                            "language": code,
                            "content_id": test_id,
                            "channel_version": 1,
                        },
                    ],
                }
            )


@skip_if_jsonschema_unavailable
def test_embed__content__all_presets_valid():
    test_id = str(uuid.uuid4())
    for preset_id in _load_preset_ids():
        with _assert_not_raises(jsonschema.ValidationError):
            _validate_embed_content_request(
                {
                    "resources": [
                        {
                            "id": test_id,
                            "channel_id": test_id,
                            "title": "Resource title",
                            "description": "Resource description",
                            "text": "Resource text",
                            "language": "en",
                            "content_id": test_id,
                            "channel_version": 1,
                            "files": [{"url": "http://localhost:8000/media/1234.zip", "preset": preset_id}],
                        },
                    ],
                }
            )


def _validate_learning_objectives(data):
    """
    :param data: Dictionary of data to validate
    :raises: jsonschema.ValidationError: When invalid
    """
    jsonschema.validate(instance=data, schema=learning_objectives.SCHEMA)


@skip_if_jsonschema_unavailable
def test_learning_objectives__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [
                    {
                        "id": uuid.uuid4().hex,
                        "text": "Learning Objective 1",
                    },
                    {
                        "id": uuid.uuid4().hex,
                        "text": "Learning Objective 2",
                        "metadata": {"key": "value"},
                    },
                ],
                "assessment_objectives": {
                    uuid.uuid4().hex: [uuid.uuid4().hex],
                    uuid.uuid4().hex: [
                        uuid.uuid4().hex,
                        uuid.uuid4().hex,
                    ],
                },
                "lesson_objectives": {
                    "abcdef1234567890abcdef1234567890": [uuid.uuid4().hex],
                    "abcdef1234567890abcdef1234567891": [uuid.uuid4().hex],
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__valid_uuid_v5():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [
                    {
                        "id": uuid.uuid5(uuid.NAMESPACE_DNS, "test").hex,
                        "text": "Learning Objective 1",
                    },
                    {
                        "id": uuid.uuid5(uuid.NAMESPACE_DNS, "test2").hex,
                        "text": "Learning Objective 2",
                        "metadata": {"key": "value"},
                    },
                ],
                "assessment_objectives": {
                    uuid.uuid5(uuid.NAMESPACE_DNS, "test").hex: [uuid.uuid5(uuid.NAMESPACE_DNS, "test3").hex],
                    uuid.uuid5(uuid.NAMESPACE_DNS, "test2").hex: [
                        uuid.uuid5(uuid.NAMESPACE_DNS, "test4").hex,
                        uuid.uuid5(uuid.NAMESPACE_DNS, "test5").hex,
                    ],
                },
                "lesson_objectives": {
                    "abcdef1234567890abcdef1234567890": [uuid.uuid5(uuid.NAMESPACE_DNS, "test6").hex],
                    "abcdef1234567890abcdef1234567891": [uuid.uuid5(uuid.NAMESPACE_DNS, "test7").hex],
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__invalid_lo_structure():
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [
                    {"id": uuid.uuid4().hex},  # Missing text
                ],
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__invalid_assessment_mapping():
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {
                    uuid.uuid4().hex: uuid.uuid4().hex,  # Should be an array
                },
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__invalid_lesson_mapping():
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {
                    "abcdef1234567890abcdef1234567890": str(uuid.uuid4()),  # Should be an array
                },
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__missing_required_fields():
    # Missing learning_objectives
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )

    # Missing lesson_objectives
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
            }
        )

    # Missing lesson_objectives
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__empty_structures():
    # Empty learning_objectives
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [],
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )

    # Empty assessment_objectives
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )

    # Empty lesson_objectives
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {},
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__invalid_uuid_format_in_learning_objectives():
    # Invalid UUID format for learning objective ID
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": "invalid-uuid", "text": "LO1"}],
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__invalid_uuid_format_in_references():
    # Invalid UUID format in assessment and lesson objective references
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {uuid.uuid4().hex: ["invalid-uuid"]},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__invalid_question_id_pattern():
    # Invalid question ID pattern (not a valid UUID v4)
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {"invalid-uuid-format": [uuid.uuid4().hex]},  # Invalid UUID format
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )


@skip_if_jsonschema_unavailable
def test_learning_objectives__invalid_lesson_id_pattern():
    # Invalid lesson ID pattern (has extra characters)
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890:extra": [uuid.uuid4().hex]},  # Has extra characters
            }
        )


def _validate_exercise_objectives(exercise_objectives):
    _validate_learning_objectives(
        {
            "learning_objectives": [{"id": uuid.uuid4().hex, "text": "LO1"}],
            "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
            "lesson_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
            "exercise_objectives": exercise_objectives,
        }
    )


@skip_if_jsonschema_unavailable
def test_learning_objectives__exercise_objectives__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_exercise_objectives(
            {
                uuid.uuid4().hex: {
                    HEX_ITEM_ID: [uuid.uuid4().hex],
                    QTI_ITEM_ID: [uuid.uuid4().hex, uuid.uuid4().hex],
                },
                uuid.uuid4().hex: {uuid.uuid4().hex: [uuid.uuid4().hex]},
            }
        )


@skip_if_jsonschema_unavailable
@pytest.mark.parametrize(
    "exercise_objectives",
    [
        pytest.param({}, id="no exercises"),
        pytest.param({uuid.uuid4().hex: {}}, id="exercise without questions"),
        pytest.param({QTI_ITEM_ID: {uuid.uuid4().hex: [uuid.uuid4().hex]}}, id="QTI item ID as exercise ID"),
        pytest.param({uuid.uuid4().hex: {WRONG_LENGTH_QTI_ITEM_IDS[0]: [uuid.uuid4().hex]}}, id="question ID too short"),
        pytest.param({uuid.uuid4().hex: {WRONG_LENGTH_QTI_ITEM_IDS[1]: [uuid.uuid4().hex]}}, id="question ID too long"),
        pytest.param({uuid.uuid4().hex: {uuid.uuid4().hex: [QTI_ITEM_ID]}}, id="QTI item ID as objective ID"),
    ],
)
def test_learning_objectives__exercise_objectives__invalid(exercise_objectives):
    with pytest.raises(jsonschema.ValidationError):
        _validate_exercise_objectives(exercise_objectives)


@skip_if_jsonschema_unavailable
def test_learning_objectives__invalid_text_patterns():
    # Empty text after trimming whitespace
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": "   "}],  # Only whitespace
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )

    # Empty text
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(
            {
                "learning_objectives": [{"id": uuid.uuid4().hex, "text": ""}],  # Empty string
                "assessment_objectives": {uuid.uuid4().hex: [uuid.uuid4().hex]},
                "lesson_objectives": {"abcdef1234567890abcdef1234567890": [uuid.uuid4().hex]},
            }
        )


def _learning_objectives_with(objective_id=HEX_ITEM_ID, assessment_ids=(HEX_ITEM_ID,), lesson_id=HEX_ITEM_ID):
    return {
        "learning_objectives": [{"id": objective_id, "text": "LO1"}],
        "assessment_objectives": {assessment_id: [HEX_ITEM_ID] for assessment_id in assessment_ids},
        "lesson_objectives": {lesson_id: [HEX_ITEM_ID]},
    }


@skip_if_jsonschema_unavailable
def test_learning_objectives__qti_item_ids__valid():
    with _assert_not_raises(jsonschema.ValidationError):
        _validate_learning_objectives(_learning_objectives_with(assessment_ids=[HEX_ITEM_ID, QTI_ITEM_ID]))


@skip_if_jsonschema_unavailable
@pytest.mark.parametrize(
    "ids",
    [{"assessment_ids": [item_id]} for item_id in WRONG_LENGTH_QTI_ITEM_IDS] + [{"objective_id": QTI_ITEM_ID}, {"lesson_id": QTI_ITEM_ID}],
)
def test_learning_objectives__qti_item_ids__invalid(ids):
    with pytest.raises(jsonschema.ValidationError):
        _validate_learning_objectives(_learning_objectives_with(**ids))
