"""Clients and credentials are reused across tool calls (each new client cost ~600ms: a new TLS
connection, and on GCP a new OAuth token). These tests pin down when an object is reused and
when a new one is made."""
import threading
from dataclasses import replace
from unittest.mock import MagicMock, patch

from config import AWSEnvironment, GCPEnvironment
from providers import clientcache
from providers.aws import auth as aws_auth
from providers.gcp import auth as gcp_auth
from providers.gcp import bigquery_tools

AWS = AWSEnvironment(name="prod", region="us-east-1", auth_mode="keys", access_key_id="AKIAONE", secret_access_key="s1")
GCP = GCPEnvironment(name="prod", project_id="p1")


def test_cached_creates_once_per_key():
    factory = MagicMock(side_effect=lambda: object())
    a = clientcache.cached(("k",), factory)
    assert clientcache.cached(("k",), factory) is a
    assert clientcache.cached(("other",), factory) is not a
    assert factory.call_count == 2


def test_clear_forgets_everything():
    a = clientcache.cached(("k",), object)
    clientcache.clear()
    assert clientcache.cached(("k",), object) is not a


def test_aws_client_is_reused_for_same_environment_and_service():
    with patch.object(aws_auth, "get_session") as get_session:
        get_session.side_effect = lambda env: MagicMock(client=MagicMock(side_effect=lambda *a, **k: object()))
        s3 = aws_auth.get_client(AWS, "s3")
        assert aws_auth.get_client(AWS, "s3") is s3
        assert aws_auth.get_client(AWS, "logs") is not s3                                   # another service
        assert aws_auth.get_client(replace(AWS, region="eu-west-1"), "s3") is not s3       # another region
        assert aws_auth.get_client(replace(AWS, secret_access_key="s2"), "s3") is not s3   # changed credentials
        assert aws_auth.get_client(replace(AWS, name="dev"), "s3") is not s3               # another environment
        assert get_session.call_count == 5


def test_aws_client_created_once_under_concurrent_calls():
    made = []

    def slow_session(env):
        def client(*a, **k):
            made.append(1)
            return object()
        return MagicMock(client=client)

    results = []
    with patch.object(aws_auth, "get_session", side_effect=slow_session):
        threads = [threading.Thread(target=lambda: results.append(aws_auth.get_client(AWS, "s3"))) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    assert len(made) == 1
    assert len({id(r) for r in results}) == 1


def test_aws_invalid_keys_still_raise_and_nothing_is_cached():
    bad = replace(AWS, secret_access_key=None)
    for _ in range(2):  # raises every time: a failed creation is not stored
        try:
            aws_auth.get_client(bad, "s3")
            raise AssertionError("expected ValueError")
        except ValueError as e:
            assert "no access keys" in str(e)


def test_gcp_credentials_loaded_once_and_refreshed_only_when_invalid():
    creds = MagicMock(valid=True, token="t1")
    with patch.object(gcp_auth.google.auth, "default", return_value=(creds, "p1")) as default:
        assert gcp_auth.get_credentials(GCP) is creds
        assert gcp_auth.get_credentials(GCP) is creds
        assert default.call_count == 1
        creds.refresh.assert_not_called()          # still valid: no new token fetched
        creds.valid = False                        # expired
        gcp_auth.get_credentials(GCP)
        assert creds.refresh.call_count == 1


def test_gcp_access_token_does_not_force_a_refresh():
    creds = MagicMock(valid=True, token="tok")
    with patch.object(gcp_auth.google.auth, "default", return_value=(creds, "p1")):
        assert gcp_auth.get_access_token(GCP) == "tok"
        assert gcp_auth.get_access_token(GCP) == "tok"
    creds.refresh.assert_not_called()


def test_gcp_environments_get_separate_credentials():
    with patch.object(gcp_auth.google.auth, "default",
                      side_effect=lambda scopes: (MagicMock(valid=True), "p")) as default:
        a = gcp_auth.get_credentials(GCP)
        b = gcp_auth.get_credentials(replace(GCP, name="dev", project_id="p2"))
    assert a is not b and default.call_count == 2


def test_bigquery_client_is_reused(gcp_config):
    gcp_config(bigquery_tools)
    with patch("providers.gcp.bigquery_tools.bigquery.Client", side_effect=lambda **k: object()) as Client, \
            patch("providers.gcp.bigquery_tools.get_credentials", return_value=MagicMock()):
        a = bigquery_tools._client("test")
        assert bigquery_tools._client("test") is a
    assert Client.call_count == 1
