"""Schnellstart: vollständig, gültige Werte, der erste gleich dem Standardwert; Schlüssel stimmen mit der Einstellung überein."""

import fvw_constants as C
import fvw_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_allowed():
    for preset in C.PRESETS.values():
        assert preset["ansicht"] in C.ANSICHT_NAMEN


def test_default_preset_equals_the_default_settings():
    assert C.PRESETS[next(iter(C.PRESETS))] == {"ansicht": C.DEFAULT_ANSICHT}


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_both_views_have_a_preset():
    assert {p["ansicht"] for p in C.PRESETS.values()} == set(C.ANSICHT_NAMEN)
