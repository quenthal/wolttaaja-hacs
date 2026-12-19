"""Several Wolt accounts: account identity and per-account entity IDs."""

from types import SimpleNamespace


def test_account_id_reads_wolt_user_from_jwt():
    import base64
    import json

    from custom_components.wolttaaja.config_flow import account_id

    def jwt(claims):
        body = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
        return f"h.{body}.s"

    assert account_id(jwt({"user": {"id": "abc"}})) == "abc"
    assert account_id(jwt({"sub": "xyz"})) == "xyz"
    assert account_id("not-a-jwt") is None
    assert account_id(None) is None


def test_named_account_gets_prefixed_entity_ids():
    from custom_components.wolttaaja.entity import WolttaajaEntity

    def entity(data):
        coordinator = SimpleNamespace(
            data=[],
            entry=SimpleNamespace(entry_id="e", data=data),
            selected=None,
            recently_delivered=None,
            async_add_listener=lambda *a, **k: None,
        )
        return WolttaajaEntity(coordinator, "active_orders", "sensor")

    assert entity({}).entity_id == "sensor.wolttaaja_active_orders"
    named = entity({"name": "Iryna"})
    assert named.entity_id == "sensor.wolttaaja_iryna_active_orders"
    assert named.device_info["name"] == "Wolttaaja Iryna"
