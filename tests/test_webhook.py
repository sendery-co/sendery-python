import base64
import hmac
import time
import unittest

from sendery import verify_webhook


class WebhookTests(unittest.TestCase):
    def test_checks_original_body_and_time(self):
        key = bytes(32)
        secret = "whsec_" + base64.b64encode(key).decode()
        body = "日本語".encode()
        for delta in [0, -310, 310]:
            stamp = str(int(time.time()) + delta)
            value = f"evt.{stamp}.日本語".encode()
            signature = base64.b64encode(hmac.digest(key, value, "sha256")).decode()
            headers = {"Webhook-Id": "evt", "webhook-timestamp": stamp, "Webhook-Signature": "v1,old v1," + signature}
            self.assertEqual(verify_webhook(secret, body, headers), delta == 0)
            self.assertFalse(verify_webhook(secret, body + b" ", headers))
            self.assertFalse(verify_webhook("whsec_", body, headers))
