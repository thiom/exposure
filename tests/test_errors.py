import io
from unittest import mock

import photos

from tests.base import BaseTestCase

class TestErrorPages(BaseTestCase):
    def test_404_page(self):
        response = self.client.get("/photo/999")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"error 404", response.data)
        self.assertIn(b"does not exist", response.data)
        self.assertIn(b'href="/"', response.data)

    def test_unknown_url_uses_error_page(self):
        response = self.client.get("/no_such_page")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"error 404", response.data)

    def test_403_page_when_logged_out_suggests_logging_in(self):
        response = self.client.get("/new_photo")
        self.assertEqual(response.status_code, 403)
        self.assertIn(b"You are not allowed to do this.", response.data)
        self.assertIn(b"You may need to log in first.", response.data)
        self.assertIn(b'href="/login"', response.data)

    def test_403_page_when_logged_in(self):
        self.register("maija")
        photo_id = self.add_photo()
        self.logout()
        self.register("uolevi")
        response = self.client.get("/edit_photo/" + str(photo_id))
        self.assertEqual(response.status_code, 403)
        self.assertIn(b"You are not allowed to do this.", response.data)
        self.assertNotIn(b"You may need to log in first.", response.data)

    def test_405_page(self):
        response = self.client.get("/create_comment")
        self.assertEqual(response.status_code, 405)
        self.assertIn(b"error 405", response.data)

    def test_413_page(self):
        self.register("maija")
        too_large = self.client.application.config["MAX_CONTENT_LENGTH"] + 1
        response = self.client.post("/create_photo", data={
            "image": (io.BytesIO(b"\x00" * too_large), "photo.jpg"),
        }, content_type="multipart/form-data")
        self.assertEqual(response.status_code, 413)
        self.assertIn(b"The upload is too large (max 50 MB).", response.data)

    def test_500_page(self):
        self.client.application.config["PROPAGATE_EXCEPTIONS"] = False
        try:
            with mock.patch.object(photos, "photo_count", side_effect=RuntimeError("boom")):
                # Flask logs the exception, so it is not lost
                with self.assertLogs(self.client.application.logger, level="ERROR"):
                    response = self.client.get("/latest")
        finally:
            self.client.application.config["PROPAGATE_EXCEPTIONS"] = None
        self.assertEqual(response.status_code, 500)
        self.assertIn(b"error 500", response.data)
        self.assertIn(b"Something went wrong on the server.", response.data)
        self.assertNotIn(b"boom", response.data)
