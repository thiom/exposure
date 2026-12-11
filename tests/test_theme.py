import re

from tests.base import BaseTestCase

class TestTheme(BaseTestCase):
    def page_theme(self, url="/latest"):
        data = self.client.get(url).data.decode()
        return re.search(r'<html lang="en" data-theme="([^"]*)">', data).group(1)

    # returns the themes of the top bar and the one that is underlined
    def theme_links(self, url="/latest"):
        data = self.client.get(url).data.decode()
        top_bar = data[data.index('<nav class="top-bar">'):data.index("</nav>")]
        names = re.findall(r'<a href="/theme/[^>]*>([^<]*)</a>', top_bar)
        chosen = re.findall(r'<a href="/theme/[^>]*aria-current="true"[^>]*>([^<]*)</a>', top_bar)
        return names, chosen

    def test_light_is_the_default(self):
        self.assertEqual(self.page_theme(), "light")
        self.assertEqual(self.theme_links(), (["light", "dark"], ["light"]))

    def test_chosen_theme_is_stored_in_a_cookie(self):
        response = self.client.get("/theme/dark?next=/latest/1")
        self.assertEqual(response.headers["Location"], "/latest/1")
        cookie = response.headers["Set-Cookie"]
        self.assertTrue(cookie.startswith("theme=dark;"))
        self.assertIn("HttpOnly", cookie)
        self.assertEqual(self.page_theme(), "dark")
        self.assertEqual(self.page_theme("/login"), "dark")
        self.assertEqual(self.theme_links(), (["light", "dark"], ["dark"]))

        self.client.get("/theme/light?next=/")
        self.assertEqual(self.page_theme(), "light")

    def test_unknown_theme(self):
        self.assertEqual(self.client.get("/theme/purple").status_code, 404)
        self.client.set_cookie("theme", "purple")
        self.assertEqual(self.page_theme(), "light")

    def test_theme_returns_only_to_pages_of_the_site(self):
        for next_url in ["https://example.com", "//example.com", "/\\example.com"]:
            response = self.client.get("/theme/dark", query_string={"next": next_url})
            self.assertEqual(response.headers["Location"], "/", msg=next_url)
        self.assertEqual(self.client.get("/theme/dark").headers["Location"], "/")

    def test_theme_links_return_to_the_same_page(self):
        data = self.client.get("/search/1?query=sea").data.decode()
        self.assertIn('href="/theme/dark?next=%2Fsearch%2F1%3Fquery%3Dsea"', data)
