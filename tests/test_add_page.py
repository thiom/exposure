from tests.base import BaseTestCase

class TestAddPage(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.register("maija")

    def test_add_link_opens_photo_tab(self):
        data = self.client.get("/").data.decode()
        left = data[data.index('class="nav-left"'):data.index('class="nav-center"')]
        self.assertIn('<a href="/new_photo">add</a>', left)

        response = self.client.get("/new_photo")
        self.assertIn(b'<a href="/new_photo" class="selected">photos</a>', response.data)
        self.assertIn(b'<a href="/new_collection">collections</a>', response.data)
        self.assertIn(b"add new photo", response.data)

    def test_collection_tab(self):
        response = self.client.get("/new_collection")
        self.assertEqual(response.headers["Location"], "/collection_draft")
        response = self.client.get("/collection_draft")
        self.assertIn(b'<a href="/new_photo">photos</a>', response.data)
        self.assertIn(b'<a href="/new_collection" class="selected">collections</a>',
                      response.data)
        self.assertIn(b"new collection", response.data)

    def test_no_photos_message_links_to_photo_tab(self):
        self.client.get("/new_collection")
        response = self.client.get("/collection_draft")
        self.assertIn(b'You have no photos yet. <a href="/new_photo">Add a photo</a> first.',
                      response.data)

    def test_old_pages_are_removed(self):
        self.assertEqual(self.client.get("/my_photos").status_code, 404)
        self.assertEqual(self.client.get("/my_collections").status_code, 404)

    def test_requires_login(self):
        self.logout()
        self.assertEqual(self.client.get("/new_photo").status_code, 403)
        self.assertEqual(self.client.get("/new_collection").status_code, 403)
