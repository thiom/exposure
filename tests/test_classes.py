from tests.base import BaseTestCase

class TestClasses(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.register("maija")

    def class_id(self, title, value):
        sql = "SELECT id FROM classes WHERE title = ? AND value = ?"
        return self.query(sql, [title, value])[0][0]

    def photo_class_ids(self, photo_id):
        sql = "SELECT class_id FROM photo_classes WHERE photo_id = ? ORDER BY class_id"
        return [row[0] for row in self.query(sql, [photo_id])]

    def update(self, photo_id, class_ids):
        return self.post("/update_photo", {"photo_id": photo_id, "description": "A photo",
                                           "class_id": class_ids})

    def test_classes_are_defined_in_database(self):
        rows = self.query("SELECT DISTINCT title FROM classes ORDER BY title")
        self.assertEqual([row[0] for row in rows], ["color", "genre", "medium"])
        self.class_id("genre", "landscape")
        self.class_id("medium", "film")
        self.class_id("color", "black and white")

    def test_forms_show_classes(self):
        photo_id = self.add_photo()
        for url in ["/new_photo", "/edit_photo/" + str(photo_id)]:
            response = self.client.get(url)
            self.assertIn(b"<legend>genre (optional)</legend>", response.data, msg=url)
            self.assertIn(b"<legend>medium (optional)</legend>", response.data, msg=url)
            self.assertIn(b"<legend>color (optional)</legend>", response.data, msg=url)
            self.assertIn(b"black and white", response.data, msg=url)

    def test_add_photo_with_classes(self):
        landscape = self.class_id("genre", "landscape")
        nature = self.class_id("genre", "nature")
        film = self.class_id("medium", "film")
        photo_id = self.add_photo(details={"class_id": [str(landscape), str(nature), str(film)]})
        self.assertEqual(self.photo_class_ids(photo_id), sorted([landscape, nature, film]))

        response = self.client.get("/photo/" + str(photo_id))
        self.assertIn(b"<dt>genre</dt>", response.data)
        self.assertIn(b"<dd>landscape, nature</dd>", response.data)
        self.assertIn(b"<dt>medium</dt>", response.data)
        self.assertIn(b"<dd>film</dd>", response.data)
        self.assertNotIn(b"<dt>color</dt>", response.data)

    def test_classes_are_optional(self):
        photo_id = self.add_photo()
        self.assertEqual(self.photo_class_ids(photo_id), [])
        response = self.client.get("/photo/" + str(photo_id))
        self.assertNotIn(b"<dt>genre</dt>", response.data)

    def test_same_class_twice_is_stored_once(self):
        street = self.class_id("genre", "street")
        photo_id = self.add_photo(details={"class_id": [str(street), str(street)]})
        self.assertEqual(self.photo_class_ids(photo_id), [street])

    def test_invalid_class_is_rejected(self):
        for value in ["999", "abc", ""]:
            response = self.upload_photo(details={"class_id": [value]})
            self.assertEqual(response.status_code, 403, msg=value)
        self.assertEqual(self.query("SELECT COUNT(*) FROM photos")[0][0], 0)

    def test_edit_page_shows_selected_classes(self):
        film = self.class_id("medium", "film")
        digital = self.class_id("medium", "digital")
        photo_id = self.add_photo(details={"class_id": [str(film)]})
        response = self.client.get("/edit_photo/" + str(photo_id)).data.decode()
        film_input = response[response.index('value="' + str(film) + '"'):]
        digital_input = response[response.index('value="' + str(digital) + '"'):]
        self.assertTrue(film_input.split("/>")[0].strip().endswith("checked"))
        self.assertFalse(digital_input.split("/>")[0].strip().endswith("checked"))

    def test_update_replaces_classes(self):
        film = self.class_id("medium", "film")
        digital = self.class_id("medium", "digital")
        portrait = self.class_id("genre", "portrait")
        photo_id = self.add_photo(details={"class_id": [str(film)]})

        self.assertEqual(self.update(photo_id, [str(digital), str(portrait)]).status_code, 302)
        self.assertEqual(self.photo_class_ids(photo_id), sorted([digital, portrait]))

        self.assertEqual(self.update(photo_id, []).status_code, 302)
        self.assertEqual(self.photo_class_ids(photo_id), [])

    def test_update_with_invalid_class_is_rejected(self):
        film = self.class_id("medium", "film")
        photo_id = self.add_photo(details={"class_id": [str(film)]})
        self.assertEqual(self.update(photo_id, ["999"]).status_code, 403)
        self.assertEqual(self.photo_class_ids(photo_id), [film])

    def test_other_user_cannot_change_classes(self):
        film = self.class_id("medium", "film")
        photo_id = self.add_photo(details={"class_id": [str(film)]})
        self.logout()
        self.register("uolevi")
        self.assertEqual(self.update(photo_id, []).status_code, 403)
        self.assertEqual(self.photo_class_ids(photo_id), [film])

    def test_remove_photo_removes_classes(self):
        film = self.class_id("medium", "film")
        photo_id = self.add_photo(details={"class_id": [str(film)]})
        self.post("/remove_photo/" + str(photo_id), {"remove": "delete photo"})
        self.assertEqual(self.query("SELECT COUNT(*) FROM photos")[0][0], 0)
        self.assertEqual(self.query("SELECT COUNT(*) FROM photo_classes")[0][0], 0)
        self.assertEqual(self.query("SELECT COUNT(*) FROM classes")[0][0], 13)
