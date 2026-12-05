from tests.base import BaseTestCase

class TestUserPage(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.register("maija")
        self.user_id = self.query("SELECT id FROM users WHERE username = 'maija'")[0][0]
        self.url = "/user/" + str(self.user_id)

    def class_id(self, title, value):
        sql = "SELECT id FROM classes WHERE title = ? AND value = ?"
        return str(self.query(sql, [title, value])[0][0])

    def comment(self, photo_id, content="Nice"):
        return self.post("/create_comment", {"photo_id": photo_id, "content": content})

    def create_collection(self, photo_ids, title="Summer"):
        self.client.get("/new_collection")
        for photo_id in photo_ids:
            self.post("/update_collection_draft", {"title": title, "description": "",
                                                   "add": photo_id})
        return self.post("/update_collection_draft", {"title": title, "description": "",
                                                      "save": "save"})

    def test_date_time_added_is_stored(self):
        date_time_added = self.query("SELECT date_time_added FROM users")[0][0]
        self.assertIsNotNone(date_time_added)
        response = self.client.get(self.url)
        self.assertIn(b"member since", response.data)
        self.assertIn(date_time_added[:10].encode(), response.data)

    def test_user_page_without_login(self):
        self.add_photo(description="Foggy morning")
        self.logout()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"<h1>maija</h1>", response.data)
        self.assertIn(b"Foggy morning", response.data)

    def test_missing_user(self):
        self.assertEqual(self.client.get("/user/999").status_code, 404)
        self.assertEqual(self.client.get("/user/999/collections").status_code, 404)

    def test_empty_user_page(self):
        self.logout()
        response = self.client.get(self.url)
        self.assertIn(b"<dt>photos</dt>\n    <dd>0</dd>", response.data)
        self.assertIn(b"maija has not added any photos yet.", response.data)
        self.assertNotIn(b'href="/new_photo"', response.data)
        self.assertNotIn(b"latest photo", response.data)
        response = self.client.get(self.url + "/collections")
        self.assertIn(b"maija has not created any collections yet.", response.data)

    def test_empty_own_user_page_links_to_add_page(self):
        response = self.client.get(self.url)
        self.assertIn(b'You have not added any photos yet. <a href="/new_photo">Add a photo</a>',
                      response.data)
        response = self.client.get(self.url + "/collections")
        self.assertIn(b"You have not created any collections yet. "
                      b'<a href="/new_collection">Create a collection</a>', response.data)

    def test_statistics(self):
        first = self.add_photo()
        second = self.add_photo()
        self.create_collection([first])
        self.comment(first)
        self.comment(second)

        self.logout()
        self.register("uolevi")
        other = self.add_photo()
        self.comment(first)
        self.comment(other)
        self.comment(other)

        response = self.client.get(self.url).data
        self.assertIn(b"<dt>photos</dt>\n    <dd>2</dd>", response)
        self.assertIn(b"<dt>collections</dt>\n    <dd>1</dd>", response)
        self.assertIn(b"<dt>comments received</dt>\n    <dd>3</dd>", response)
        self.assertIn(b"<dt>comments written</dt>\n    <dd>2</dd>", response)
        self.assertIn(b"<dt>latest photo</dt>", response)

    def test_class_counts(self):
        landscape = self.class_id("genre", "landscape")
        street = self.class_id("genre", "street")
        film = self.class_id("medium", "film")
        self.add_photo(details={"class_id": [landscape, film]})
        self.add_photo(details={"class_id": [landscape]})
        self.add_photo(details={"class_id": [street]})

        self.logout()
        self.register("uolevi")
        self.add_photo(details={"class_id": [street]})

        response = self.client.get(self.url).data
        self.assertIn(b"<dt>genre</dt>\n    <dd>landscape (2), street (1)</dd>", response)
        self.assertIn(b"<dt>medium</dt>\n    <dd>film (1)</dd>", response)
        self.assertNotIn(b"<dt>color</dt>", response)

    def test_shows_only_own_items(self):
        self.add_photo(description="Mine")
        self.create_collection([self.add_photo(description="Mine too")], title="My set")
        self.logout()
        self.register("uolevi")
        other = self.add_photo(description="Theirs")
        self.create_collection([other], title="Their set")

        response = self.client.get(self.url)
        self.assertIn(b"Mine", response.data)
        self.assertNotIn(b"Theirs", response.data)
        response = self.client.get(self.url + "/collections")
        self.assertIn(b"My set", response.data)
        self.assertNotIn(b"Their set", response.data)

    def test_photo_pagination(self):
        photo_ids = [self.add_photo() for _ in range(21)]
        response = self.client.get(self.url)
        self.assertIn(b"1 / 2", response.data)
        self.assertIn(b"/photo/" + str(photo_ids[-1]).encode(), response.data)
        self.assertNotIn(b'"/photo/' + str(photo_ids[0]).encode() + b"?", response.data)

        response = self.client.get(self.url + "/2")
        self.assertIn(b"2 / 2", response.data)
        self.assertIn(b'"/photo/' + str(photo_ids[0]).encode() + b"?", response.data)

        self.assertEqual(self.client.get(self.url + "/0").headers["Location"], self.url + "/1")
        self.assertEqual(self.client.get(self.url + "/3").headers["Location"], self.url + "/2")

    def test_collection_pagination_redirects(self):
        url = self.url + "/collections/"
        self.assertEqual(self.client.get(url + "0").headers["Location"], url + "1")
        self.assertEqual(self.client.get(url + "5").headers["Location"], url + "1")

    def test_links_to_user_page(self):
        photo_id = self.add_photo()
        self.comment(photo_id)
        self.create_collection([photo_id])
        collection_id = self.query("SELECT id FROM collections")[0][0]
        link = b'<a href="' + self.url.encode() + b'">maija</a>'

        response = self.client.get("/photo/" + str(photo_id))
        self.assertEqual(response.data.count(link), 2)
        response = self.client.get("/collection/" + str(collection_id))
        self.assertIn(link, response.data)

    def test_username_is_escaped(self):
        self.logout()
        self.register("<b>bold</b>")
        user_id = self.query("SELECT id FROM users WHERE username = '<b>bold</b>'")[0][0]
        response = self.client.get("/user/" + str(user_id))
        self.assertNotIn(b"<b>bold</b>", response.data)
        self.assertIn(b"&lt;b&gt;bold&lt;/b&gt;", response.data)
