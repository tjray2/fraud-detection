from risk_rules import label_risk, score_transaction


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_large_amount_adds_risk():
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 1200,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    assert score_transaction(tx) >= 25


def low_risk_tx(**overrides):
    """A clean baseline transaction; override one field to test a single rule."""
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 50,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    tx.update(overrides)
    return tx


def test_baseline_transaction_is_low_risk():
    assert score_transaction(low_risk_tx()) == 0


def test_high_risk_device_adds_more_risk_than_medium_device():
    medium = score_transaction(low_risk_tx(device_risk_score=45))
    high = score_transaction(low_risk_tx(device_risk_score=85))
    assert medium == 10
    assert high == 25
    assert high > medium


def test_international_adds_risk():
    assert score_transaction(low_risk_tx(is_international=1)) == 15


def test_high_velocity_adds_more_risk_than_moderate_velocity():
    moderate = score_transaction(low_risk_tx(velocity_24h=4))
    high = score_transaction(low_risk_tx(velocity_24h=8))
    assert moderate == 5
    assert high == 20
    assert high > moderate


def test_prior_chargebacks_add_risk():
    assert score_transaction(low_risk_tx(prior_chargebacks=1)) == 5
    assert score_transaction(low_risk_tx(prior_chargebacks=2)) == 20
    assert score_transaction(low_risk_tx(prior_chargebacks=3)) == 20


def test_failed_logins_add_risk():
    assert score_transaction(low_risk_tx(failed_logins_24h=3)) == 10
    assert score_transaction(low_risk_tx(failed_logins_24h=6)) == 20


def test_score_is_capped_at_100():
    tx = low_risk_tx(
        device_risk_score=90,
        is_international=1,
        amount_usd=5000,
        velocity_24h=10,
        failed_logins_24h=8,
        prior_chargebacks=3,
    )
    assert score_transaction(tx) == 100


def test_account_takeover_profile_is_labeled_high():
    # Mirrors transaction 50003: confirmed fraud that previously scored 0.
    tx = low_risk_tx(
        device_risk_score=81,
        is_international=1,
        amount_usd=1250,
        velocity_24h=6,
        failed_logins_24h=5,
        prior_chargebacks=0,
    )
    assert label_risk(score_transaction(tx)) == "high"


def test_large_purchase_from_clean_vip_account_is_not_high():
    # Mirrors transactions 50005/50018: legitimate large travel purchases.
    tx = low_risk_tx(device_risk_score=52, amount_usd=2200)
    assert label_risk(score_transaction(tx)) != "high"
