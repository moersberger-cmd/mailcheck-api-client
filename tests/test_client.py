import json
import unittest
from mailcheck import MailCheckClient, MailCheckError


class TestMailCheckClient(unittest.TestCase):
    def test_check_email_and_should_block(self):
        captured = {}

        def fake_transport(method, url, headers, body, timeout):
            captured["method"] = method
            captured["url"] = url
            captured["headers"] = headers
            captured["body"] = json.loads(body.decode("utf-8"))
            resp = {
                "ergebnis": "wegwerf",
                "punkte": 98,
                "domain": "mailinator.com",
                "empfehlung": "ablehnen",
                "gruende": [{"code": "liste", "text": "Wegwerf-Domain"}],
            }
            return 200, json.dumps(resp).encode("utf-8")

        client = MailCheckClient(api_key="mc_test", transport=fake_transport)
        self.assertTrue(client.should_block("  user@mailinator.com "))
        self.assertEqual(captured["method"], "POST")
        self.assertEqual(captured["url"], "https://mailcheck.moersbergerit.de/api/v1/pruefen")
        self.assertEqual(captured["headers"]["X-API-Key"], "mc_test")
        self.assertEqual(captured["body"], {"email": "user@mailinator.com"})

    def test_error_status_raises(self):
        def fake_transport(method, url, headers, body, timeout):
            return 429, json.dumps({"fehler": "rate_limit"}).encode("utf-8")

        client = MailCheckClient(transport=fake_transport)
        with self.assertRaises(MailCheckError) as ctx:
            client.status()
        self.assertEqual(ctx.exception.status_code, 429)


if __name__ == "__main__":
    unittest.main()
