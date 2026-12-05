import db

def get_all_classes():
    sql = "SELECT id, title, value FROM classes ORDER BY id"
    result = db.query(sql)

    all_classes = {}
    for row in result:
        all_classes.setdefault(row["title"], []).append(row)
    return all_classes

def get_classes(photo_id):
    sql = """SELECT classes.title, classes.value
             FROM classes, photo_classes
             WHERE classes.id = photo_classes.class_id AND
                   photo_classes.photo_id = ?
             ORDER BY classes.id"""
    result = db.query(sql, [photo_id])

    photo_classes = {}
    for row in result:
        photo_classes.setdefault(row["title"], []).append(row["value"])
    return photo_classes

def get_class_ids(photo_id):
    sql = "SELECT class_id FROM photo_classes WHERE photo_id = ?"
    return [row["class_id"] for row in db.query(sql, [photo_id])]

def parse_class_ids(values):
    sql = "SELECT id FROM classes"
    valid_ids = {row["id"] for row in db.query(sql)}

    class_ids = []
    for value in values:
        try:
            class_id = int(value)
        except ValueError:
            return None
        if class_id not in valid_ids:
            return None
        if class_id not in class_ids:
            class_ids.append(class_id)
    return class_ids

def set_classes(photo_id, class_ids):
    remove_classes(photo_id)
    sql = "INSERT INTO photo_classes (photo_id, class_id) VALUES (?, ?)"
    for class_id in class_ids:
        db.execute(sql, [photo_id, class_id])

def remove_classes(photo_id):
    sql = "DELETE FROM photo_classes WHERE photo_id = ?"
    db.execute(sql, [photo_id])
