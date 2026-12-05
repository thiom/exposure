from werkzeug.security import check_password_hash, generate_password_hash

import db

def get_user(user_id):
    sql = "SELECT id, username, date_time_added FROM users WHERE id = ?"
    result = db.query(sql, [user_id])
    return result[0] if result else None

def create_user(username, password):
    password_hash = generate_password_hash(password)
    sql = """INSERT INTO users (username, password_hash, date_time_added)
             VALUES (?, ?, datetime('now'))"""
    db.execute(sql, [username, password_hash])
    return db.last_insert_id()

def get_statistics(user_id):
    sql = """SELECT (SELECT COUNT(*) FROM photos
                     WHERE user_id = ?) photo_count,
                    (SELECT COUNT(*) FROM collections
                     WHERE user_id = ?) collection_count,
                    (SELECT COUNT(*) FROM comments, photos
                     WHERE comments.photo_id = photos.id AND
                           photos.user_id = ?) comments_received,
                    (SELECT COUNT(*) FROM comments
                     WHERE user_id = ?) comments_written,
                    (SELECT MAX(date_time_added) FROM photos
                     WHERE user_id = ?) latest_photo"""
    return db.query(sql, [user_id] * 5)[0]

def get_class_counts(user_id):
    sql = """SELECT classes.title, classes.value, COUNT(*) photo_count
             FROM classes, photo_classes, photos
             WHERE classes.id = photo_classes.class_id AND
                   photo_classes.photo_id = photos.id AND
                   photos.user_id = ?
             GROUP BY classes.id
             ORDER BY classes.title, photo_count DESC, classes.id"""
    result = db.query(sql, [user_id])

    class_counts = {}
    for row in result:
        class_counts.setdefault(row["title"], []).append(row)
    return class_counts

def check_login(username, password):
    sql = "SELECT id, password_hash FROM users WHERE username = ?"
    result = db.query(sql, [username])
    if not result:
        return None

    user_id = result[0]["id"]
    password_hash = result[0]["password_hash"]
    if check_password_hash(password_hash, password):
        return user_id
    else:
        return None
