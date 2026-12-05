import re

from tests.base import BaseTestCase

class TestCurrentPageInNavigation(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.register("maija")
        self.photo_id = self.add_photo()

    # returns the texts of the top bar links that are marked as the current page
    def current(self, url):
        response = self.client.get(url, follow_redirects=True)
        self.assertEqual(response.status_code, 200, msg=url)
        data = response.data.decode()
        top_bar = data[data.index('<nav class="top-bar">'):data.index("</nav>")]
        return re.findall(r'<a [^>]*aria-current="page"[^>]*>([^<]*)</a>', top_bar)

    def test_latest(self):
        for url in ["/latest", "/latest/1", "/collections", "/collections/1"]:
            self.assertEqual(self.current(url), ["latest"], msg=url)

    def test_add(self):
        self.assertEqual(self.current("/new_photo"), ["add"])
        self.assertEqual(self.current("/new_collection"), ["add"])

    def test_editing_a_collection_is_not_add(self):
        self.client.get("/new_collection")
        self.post("/update_collection_draft", {"title": "Summer", "description": "",
                                               "add": self.photo_id})
        response = self.post("/update_collection_draft", {"title": "Summer", "description": "",
                                                          "save": "1"})
        collection_id = response.headers["Location"].split("/")[-1]
        self.assertEqual(self.current("/edit_collection/" + collection_id), [])

    def test_own_user_page(self):
        self.assertEqual(self.current("/user/1"), ["maija"])
        self.assertEqual(self.current("/user/1/collections"), ["maija"])

    def test_other_user_page(self):
        self.logout()
        self.register("uolevi")
        self.assertEqual(self.current("/user/1"), [])
        self.assertEqual(self.current("/user/2"), ["uolevi"])

    def test_other_pages(self):
        for url in ["/", "/photo/" + str(self.photo_id), "/search?query=photo",
                    "/edit_photo/" + str(self.photo_id)]:
            self.assertEqual(self.current(url), [], msg=url)

    def test_logged_out(self):
        self.logout()
        self.assertEqual(self.current("/latest"), ["latest"])
        self.assertEqual(self.current("/user/1"), [])
