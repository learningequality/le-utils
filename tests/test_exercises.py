# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from le_utils.constants import exercises


def test_QTI_is_in_question_choices():
    assert exercises.QTI == "QTI"
    assert (exercises.QTI, "QTI") in exercises.question_choices


def test_every_mastery_model_is_either_for_resources_or_excluded():
    not_for_resources = ("pre_post_test", "spaced_practice")
    assert sorted(exercises.RESOURCE_MASTERY_MODELS + not_for_resources) == sorted(model for model, _ in exercises.MASTERY_MODELS)
