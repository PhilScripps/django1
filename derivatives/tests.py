from django.test import TestCase, Client


class StatusTest(TestCase):
    def test_status(self):
        c = Client()
        resp = c.get('/derivatives/status/')
        self.assertEqual(resp.status_code, 200)
