# Fills the database with a large amount of test data for testing the
# efficiency of the application.
#
# Usage (the database must be new and empty):
#   sqlite3 database.db < schema.sql
#   python3 seed.py [database]
#
# All users have the password "secret-password", so you can log in as
# e.g. user1.

import base64
import random
import sqlite3
import sys

from werkzeug.security import generate_password_hash

USER_COUNT = 1000
PHOTO_COUNT = 10**5
COMMENT_COUNT = 10**6
TAG_COUNT = 1000
TAGS_PER_PHOTO = 3
COLLECTION_COUNT = 10**4
PHOTOS_PER_COLLECTION = 10
PASSWORD = "secret-password"

# a small 18 x 12 JPEG image that is used for every photo, so that the
# database stays small (about 800 bytes per photo)
IMAGE = base64.b64decode(
    "/9j/4AAQSkZJRgABAQAASABIAAD/4QCARXhpZgAATU0AKgAAAAgABAEaAAUAAAABAAAAPgEbAAUA"
    "AAABAAAARgEoAAMAAAABAAIAAIdpAAQAAAABAAAATgAAAAAAAABIAAAAAQAAAEgAAAABAAOgAQAD"
    "AAAAAQABAACgAgAEAAAAAQAAABKgAwAEAAAAAQAAAAwAAAAA/8AAEQgADAASAwEiAAIRAQMRAf/E"
    "AB8AAAEFAQEBAQEBAAAAAAAAAAABAgMEBQYHCAkKC//EALUQAAIBAwMCBAMFBQQEAAABfQECAwAE"
    "EQUSITFBBhNRYQcicRQygZGhCCNCscEVUtHwJDNicoIJChYXGBkaJSYnKCkqNDU2Nzg5OkNERUZH"
    "SElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6g4SFhoeIiYqSk5SVlpeYmZqio6Slpqeoqaqys7S1"
    "tre4ubrCw8TFxsfIycrS09TV1tfY2drh4uPk5ebn6Onq8fLz9PX29/j5+v/EAB8BAAMBAQEBAQEB"
    "AQEAAAAAAAABAgMEBQYHCAkKC//EALURAAIBAgQEAwQHBQQEAAECdwABAgMRBAUhMQYSQVEHYXET"
    "IjKBCBRCkaGxwQkjM1LwFWJy0QoWJDThJfEXGBkaJicoKSo1Njc4OTpDREVGR0hJSlNUVVZXWFla"
    "Y2RlZmdoaWpzdHV2d3h5eoKDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXG"
    "x8jJytLT1NXW19jZ2uLj5OXm5+jp6vLz9PX29/j5+v/bAEMACQkJCQkJEAkJEBYQEBAWHhYWFhYe"
    "Jh4eHh4eJi4mJiYmJiYuLi4uLi4uLjc3Nzc3N0BAQEBASEhISEhISEhISP/bAEMBCwwMEhESHxER"
    "H0szKjNLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS//d"
    "AAQAAv/aAAwDAQACEQMRAD8A1Rq1v/z0FPGrW/8Az0Fee72pd7V6Hs0cymz0L+17f/noKP7Xt/8A"
    "noK8+3tRval7JF+0Z//Z"
)

def minutes_ago(minutes):
    # a modifier for SQLite's datetime function, given as an SQL parameter
    return "-" + str(minutes) + " minutes"

def main():
    database = sys.argv[1] if len(sys.argv) > 1 else "database.db"
    con = sqlite3.connect(database)

    if con.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
        print("The database " + database + " is not empty. Create a new one with")
        print("  sqlite3 " + database + " < schema.sql")
        sys.exit(1)

    random.seed(1)
    class_ids = [row[0] for row in con.execute("SELECT id FROM classes")]

    password_hash = generate_password_hash(PASSWORD)
    for i in range(1, USER_COUNT + 1):
        con.execute("""INSERT INTO users (username, password_hash, date_time_added)
                       VALUES (?, ?, datetime('now', '-1 year'))""",
                    ["user" + str(i), password_hash])

    for i in range(1, TAG_COUNT + 1):
        con.execute("INSERT INTO tags (title) VALUES (?)", ["tag" + str(i)])

    # the photos are added one minute apart, the newest last
    for i in range(1, PHOTO_COUNT + 1):
        user_id = random.randint(1, USER_COUNT)
        con.execute("""INSERT INTO photos (user_id, image, description, camera,
                                           focal_length, aperture, shutter_speed,
                                           date_time_added)
                       VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now', ?))""",
                    [user_id, IMAGE, "photo " + str(i), "camera " + str(user_id % 50),
                     random.choice([24, 35, 50, 85]), random.choice([1.8, 2.8, 5.6, 8]),
                     random.choice([60, 125, 250, 1000]), minutes_ago(PHOTO_COUNT - i)])
        for tag_id in random.sample(range(1, TAG_COUNT + 1), TAGS_PER_PHOTO):
            con.execute("INSERT INTO photo_tags (photo_id, tag_id) VALUES (?, ?)",
                        [i, tag_id])
        for class_id in random.sample(class_ids, 2):
            con.execute("INSERT INTO photo_classes (photo_id, class_id) VALUES (?, ?)",
                        [i, class_id])

    for i in range(1, COMMENT_COUNT + 1):
        con.execute("""INSERT INTO comments (photo_id, user_id, content, sent_at)
                       VALUES (?, ?, ?, datetime('now'))""",
                    [random.randint(1, PHOTO_COUNT), random.randint(1, USER_COUNT),
                     "comment " + str(i)])

    # a collection contains photos of its owner
    user_photos = {}
    for photo_id, user_id in con.execute("SELECT id, user_id FROM photos"):
        user_photos.setdefault(user_id, []).append(photo_id)
    owners = list(user_photos)
    for i in range(1, COLLECTION_COUNT + 1):
        user_id = random.choice(owners)
        photo_ids = user_photos[user_id]
        con.execute("""INSERT INTO collections (user_id, title, description, date_time_added)
                       VALUES (?, ?, ?, datetime('now', ?))""",
                    [user_id, "collection " + str(i), "description " + str(i),
                     minutes_ago(COLLECTION_COUNT - i)])
        collection_id = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        count = min(PHOTOS_PER_COLLECTION, len(photo_ids))
        for position, photo_id in enumerate(random.sample(photo_ids, count)):
            con.execute("""INSERT INTO collection_photos (collection_id, photo_id, position)
                           VALUES (?, ?, ?)""", [collection_id, photo_id, position])

    con.commit()
    con.close()

main()
