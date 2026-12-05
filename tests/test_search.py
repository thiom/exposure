from tests.base import BaseTestCase

class TestSearch(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.register("maija")
        self.sunset_id = self.add_photo(description="Sunset over the lake", tags="nature")
        self.city_id = self.add_photo(description="Rainy evening", tags="street, city")
        self.logout()
        self.register("uolevi")

    def image(self, photo_id):
        return b'src="/image/' + str(photo_id).encode() + b'"'

    def test_index_has_search_form(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'action="/search"', response.data)

    def test_search_by_description(self):
        response = self.client.get("/search?query=sunset")
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.image(self.sunset_id), response.data)
        self.assertNotIn(self.image(self.city_id), response.data)

    def test_search_by_tag(self):
        response = self.client.get("/search?query=street")
        self.assertIn(self.image(self.city_id), response.data)
        self.assertNotIn(self.image(self.sunset_id), response.data)

    def test_photo_with_many_matching_tags_is_listed_once(self):
        response = self.client.get("/search?query=t")
        self.assertEqual(response.data.count(self.image(self.city_id)), 1)

    def test_search_without_login(self):
        self.logout()
        response = self.client.get("/search?query=lake")
        self.assertIn(self.image(self.sunset_id), response.data)

    def test_no_results_stays_on_index(self):
        response = self.client.get("/search?query=mountain")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No photos found", response.data)
        self.assertIn(b'value="mountain"', response.data)
        self.assertNotIn(b'src="/image/', response.data)

    def test_empty_query_redirects_to_index(self):
        response = self.client.get("/search?query=")
        self.assertEqual(response.headers["Location"], "/")

    def test_query_is_not_sql(self):
        response = self.client.get("/search?query=%27%20OR%201=1%20--")
        self.assertIn(b"No photos found", response.data)

class TestSearchPagination(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.register("maija")
        # added in order, so the newest photo is shown first
        self.lake_ids = [self.add_photo(description="Lake " + str(i)) for i in range(21)]
        self.other_id = self.add_photo(description="Forest")

    def image(self, photo_id):
        return b'src="/image/' + str(photo_id).encode() + b'"'

    def test_first_page_has_20_newest_photos(self):
        response = self.client.get("/search?query=lake")
        self.assertEqual(response.data.count(b'src="/image/'), 20)
        self.assertIn(self.image(self.lake_ids[-1]), response.data)
        self.assertNotIn(self.image(self.lake_ids[0]), response.data)
        self.assertNotIn(self.image(self.other_id), response.data)
        self.assertIn(b"1 / 2", response.data)
        self.assertIn(b'href="/search/2?query=lake"', response.data)

    def test_second_page(self):
        response = self.client.get("/search/2?query=lake")
        self.assertEqual(response.data.count(b'src="/image/'), 1)
        self.assertIn(self.image(self.lake_ids[0]), response.data)
        self.assertIn(b"2 / 2", response.data)
        self.assertIn(b'href="/search/1?query=lake"', response.data)
        self.assertIn(b'value="lake"', response.data)

    def test_page_number_limits_keep_query(self):
        response = self.client.get("/search/0?query=lake")
        self.assertEqual(response.headers["Location"], "/search/1?query=lake")
        response = self.client.get("/search/9?query=lake")
        self.assertEqual(response.headers["Location"], "/search/2?query=lake")

    def test_query_is_quoted_in_links(self):
        self.add_photo(description="Sun & sea")
        response = self.client.get("/search/9?query=sun%20%26%20sea")
        self.assertEqual(response.headers["Location"], "/search/1?query=sun%20%26%20sea")

    def test_photo_with_many_matching_tags_is_counted_once(self):
        for i in range(20):
            self.add_photo(description="Photo", tags="sea, seaside, sea view " + str(i))
        response = self.client.get("/search?query=sea")
        self.assertIn(b"1 / 1", response.data)
        self.assertEqual(response.data.count(b'src="/image/'), 20)

    def test_back_returns_to_same_page(self):
        response = self.client.get("/search/2?query=lake")
        self.assertIn(b"?back=/search/2%3Fquery%3Dlake", response.data)
        photo_url = "/photo/" + str(self.lake_ids[0])
        response = self.client.get(photo_url, query_string={"back": "/search/2?query=lake"})
        self.assertIn(b'href="/search/2?query=lake" class="button">back', response.data)

    def test_empty_query_on_other_page_redirects_to_index(self):
        response = self.client.get("/search/2?query=")
        self.assertEqual(response.headers["Location"], "/")
