from django.test import SimpleTestCase


class HealthCheckTest(SimpleTestCase):
    def test_health_returns_ok(self):
        res = self.client.get("/health/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.content, b"ok")
