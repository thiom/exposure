# Tests for the security problems in part 8 of the course material:
# CSRF, SQL injection and XSS.

import glob

from tests.base import BaseTestCase

class SecurityTestCase(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.register("maija")
        self.photo_id = self.add_photo(tags="sea")
        self.collection_id = self.create_collection()

    def create_collection(self):
        return self.create_collection_of(self.photo_id)

    def create_collection_of(self, photo_id):
        self.client.get("/new_collection")
        data = {"title": "Summer", "description": ""}
        self.post("/update_collection_draft", dict(data, add=photo_id))
        response = self.post("/update_collection_draft", dict(data, save="1"))
        return int(response.headers["Location"].split("/")[-1])

    def count(self, table):
        return self.query("SELECT COUNT(*) FROM " + table)[0][0]

class TestCsrf(SecurityTestCase):
    def post_routes(self):
        tag_id = self.query("SELECT id FROM tags")[0][0]
        return {
            "/create_photo": {"description": "x"},
            "/update_photo": {"photo_id": self.photo_id, "description": "changed"},
            "/create_comment": {"photo_id": self.photo_id, "content": "x"},
            "/add_tag": {"photo_id": self.photo_id, "title": "lake"},
            "/remove_tag": {"photo_id": self.photo_id, "tag_id": tag_id},
            "/update_collection_draft": {"title": "x", "description": "", "save": "1"},
            "/remove_collection/" + str(self.collection_id): {"remove": "1"},
            "/remove_photo/" + str(self.photo_id): {"remove": "1"},
        }

    def assert_nothing_changed(self):
        self.assertEqual(self.count("photos"), 1)
        self.assertEqual(self.count("comments"), 0)
        self.assertEqual(self.count("photo_tags"), 1)
        self.assertEqual(self.count("collections"), 1)
        description = self.query("SELECT description FROM photos")[0][0]
        self.assertNotEqual(description, "changed")

    def test_every_post_route_requires_csrf_token(self):
        for url, data in self.post_routes().items():
            with self.subTest(url=url):
                response = self.client.post(url, data=data)
                self.assertEqual(response.status_code, 403)
        self.assert_nothing_changed()

    def test_every_post_route_rejects_wrong_csrf_token(self):
        for url, data in self.post_routes().items():
            with self.subTest(url=url):
                response = self.client.post(url, data=dict(data, csrf_token="wrong"))
                self.assertEqual(response.status_code, 403)
        self.assert_nothing_changed()

    def test_csrf_token_of_another_session_is_rejected(self):
        own_token = self.csrf_token()
        self.logout()
        self.login("maija")
        self.assertNotEqual(self.csrf_token(), own_token)
        for url, data in self.post_routes().items():
            with self.subTest(url=url):
                response = self.client.post(url, data=dict(data, csrf_token=own_token))
                self.assertEqual(response.status_code, 403)
        self.assert_nothing_changed()

    def test_every_post_form_has_csrf_token(self):
        pages = [
            "/new_photo",
            "/edit_photo/" + str(self.photo_id),
            "/photo/" + str(self.photo_id),
            "/tags/" + str(self.photo_id),
            "/remove_photo/" + str(self.photo_id),
            "/remove_collection/" + str(self.collection_id),
            "/new_collection",
        ]
        token = 'name="csrf_token" value="' + self.csrf_token() + '"'
        for url in pages:
            with self.subTest(url=url):
                html = self.client.get(url, follow_redirects=True).data.decode()
                self.assertGreater(html.count('method="post"'), 0)
                self.assertEqual(html.count('method="post"'), html.count(token))

class TestSqlInjection(SecurityTestCase):
    ATTACKS = ["' OR 1=1 --", "%' --", "\"; DROP TABLE photos; --", "x' WHERE 1=1 --"]

    def test_search_queries_are_not_sql(self):
        for attack in self.ATTACKS:
            with self.subTest(attack=attack):
                response = self.client.get("/search", query_string={"query": attack})
                self.assertIn(b"No photos found", response.data)
                response = self.client.get("/collections", query_string={"query": attack})
                self.assertEqual(response.status_code, 200)
                self.assertNotIn(b'class="collection-card"', response.data)
        self.assertEqual(self.count("photos"), 1)

    def test_stored_text_is_not_sql(self):
        self.add_photo()
        for attack in self.ATTACKS:
            self.post("/create_comment", {"photo_id": self.photo_id, "content": attack})
            self.post("/update_photo", {"photo_id": self.photo_id, "description": attack})
            self.assertEqual(self.query("SELECT description FROM photos WHERE id = ?",
                                        [self.photo_id])[0][0], attack)
        contents = [row[0] for row in self.query("SELECT content FROM comments")]
        self.assertEqual(contents, self.ATTACKS)
        # the other photo was not changed
        self.assertEqual(self.query("SELECT COUNT(*) FROM photos WHERE description = ?",
                                    ["A photo"])[0][0], 1)

    def test_login_is_not_sql(self):
        self.logout()
        self.login("maija' --", "wrong-password")
        self.login("' OR 1=1 --", "wrong-password")
        with self.client.session_transaction() as session:
            self.assertNotIn("user_id", session)

class TestXss(SecurityTestCase):
    ATTACK = "<script>alert(1)</script>"
    ESCAPED = b"&lt;script&gt;alert(1)&lt;/script&gt;"

    def assert_escaped(self, url):
        html = self.client.get(url).data
        self.assertNotIn(self.ATTACK.encode(), html)
        self.assertIn(self.ESCAPED, html)

    def test_photo_description_and_comment_are_escaped(self):
        self.post("/update_photo", {"photo_id": self.photo_id, "description": self.ATTACK})
        self.post("/create_comment", {"photo_id": self.photo_id, "content": self.ATTACK})
        self.assert_escaped("/photo/" + str(self.photo_id))
        self.assert_escaped("/edit_photo/" + str(self.photo_id))

    def test_username_is_escaped(self):
        self.logout()
        self.register(self.ATTACK)
        photo_id = self.add_photo()
        self.post("/create_comment", {"photo_id": photo_id, "content": "x"})
        self.create_collection_of(photo_id)
        self.assert_escaped("/photo/" + str(photo_id))
        self.assert_escaped("/collections")

    def test_search_query_is_escaped(self):
        response = self.client.get("/search", query_string={"query": self.ATTACK})
        self.assertNotIn(self.ATTACK.encode(), response.data)
        response = self.client.get("/collections", query_string={"query": self.ATTACK})
        self.assertNotIn(self.ATTACK.encode(), response.data)

    def test_templates_do_not_disable_escaping(self):
        for path in glob.glob("templates/*.html"):
            with open(path, encoding="utf-8") as file:
                content = file.read()
            with self.subTest(path=path):
                self.assertNotIn("| safe", content)
                self.assertNotIn("|safe", content)
                self.assertNotIn("autoescape", content)

    def test_image_is_served_as_jpeg(self):
        response = self.client.get("/image/" + str(self.photo_id))
        self.assertEqual(response.headers["Content-Type"], "image/jpeg")
