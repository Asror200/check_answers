import aiosqlite

DB_NAME = "database.db"


# =========================
# INIT DB
# =========================
async def init_db():

    async with aiosqlite.connect(DB_NAME) as db:

        # =========================
        # TESTS TABLE
        # =========================
        await db.execute("""
        CREATE TABLE IF NOT EXISTS tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_name TEXT,
            test_code TEXT UNIQUE,
            answers TEXT,
            is_active INTEGER DEFAULT 1,
            start_time TEXT,
            end_time TEXT,
            result_message TEXT
        )
        """)

        # =========================
        # USERS TABLE
        # =========================
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE,
            fullname TEXT,
            school TEXT,
            grade TEXT
        )
        """)

        # =========================
        # RESULTS TABLE
        # =========================
        await db.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            test_id INTEGER,
            score INTEGER,
            spent_time INTEGER
        )
        """)

        # =========================
        # SETTINGS TABLE (WATERMARK)
        # =========================
        await db.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY,
            watermark_text TEXT
        )
        """)

        # default row
        await db.execute("""
        INSERT OR IGNORE INTO settings (
            id,
            watermark_text
        )
        VALUES (
            1,
            NULL
        )
        """)

        await db.commit()

        # =========================
        # CERTIFICATES
        # =========================
        await db.execute("""
                         CREATE TABLE IF NOT EXISTS certificates
                         (
                             id
                             INTEGER
                             PRIMARY
                             KEY
                             AUTOINCREMENT,
                             title
                             TEXT,
                             text_template
                             TEXT,
                             min_percent
                             INTEGER
                             DEFAULT
                             70,
                             template_path
                             TEXT,
                             is_active
                             INTEGER
                             DEFAULT
                             1
                         )
                         """)
        # =========================
        # CERTIFICATE ↔ TESTS
        # =========================
        await db.execute("""
                         CREATE TABLE IF NOT EXISTS certificate_tests
                         (
                             id
                             INTEGER
                             PRIMARY
                             KEY
                             AUTOINCREMENT,
                             certificate_id
                             INTEGER,
                             test_id
                             INTEGER
                         )
                         """)


# =========================
# TESTS
# =========================
async def add_test(name, code, answers):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        INSERT INTO tests (
            test_name,
            test_code,
            answers
        )
        VALUES (?, ?, ?)
        """, (name, code, answers))

        await db.commit()


async def get_test_by_code(code):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT * FROM tests
        WHERE test_code = ?
        """, (code,))

        return await cursor.fetchone()


async def get_test_by_id(test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT * FROM tests
        WHERE id = ?
        """, (test_id,))

        return await cursor.fetchone()


async def get_all_tests():

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT * FROM tests
        """)

        return await cursor.fetchall()


# =========================
# USERS
# =========================
async def add_user(telegram_id, fullname, school, grade):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        INSERT OR IGNORE INTO users (
            telegram_id,
            fullname,
            school,
            grade
        )
        VALUES (?, ?, ?, ?)
        """, (telegram_id, fullname, school, grade))

        await db.commit()


async def get_user(telegram_id):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT * FROM users
        WHERE telegram_id = ?
        """, (telegram_id,))

        return await cursor.fetchone()


async def get_all_users():

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT telegram_id FROM users
        """)

        return await cursor.fetchall()


# =========================
# RESULTS
# =========================
async def add_result(user_id, test_id, score, spent_time):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        INSERT INTO results (
            user_id,
            test_id,
            score,
            spent_time
        )
        VALUES (?, ?, ?, ?)
        """, (user_id, test_id, score, spent_time))

        await db.commit()


async def get_test_results(test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT
            results.score,
            results.spent_time,
            users.fullname,
            users.school,
            users.grade
        FROM results
        JOIN users ON results.user_id = users.id
        WHERE results.test_id = ?
        ORDER BY results.score DESC, results.spent_time ASC
        """, (test_id,))

        return await cursor.fetchall()


async def get_test_results_for_excel(test_id):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
                                  SELECT users.fullname,
                                         users.school,
                                         users.grade,
                                         results.score,
                                         results.spent_time
                                  FROM results
                                           JOIN users ON results.user_id = users.id
                                  WHERE results.test_id = ?
                                  ORDER BY results.score DESC, results.spent_time ASC
                                  """, (test_id,))  # 🔥 ENG MUHIM JOY

        return await cursor.fetchall()

# =========================
# DELETE TEST
# =========================
async def delete_test(test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        DELETE FROM results
        WHERE test_id = ?
        """, (test_id,))

        await db.execute("""
        DELETE FROM tests
        WHERE id = ?
        """, (test_id,))

        await db.commit()


# =========================
# EDIT ANSWERS
# =========================
async def edit_test_answers(
    test_id,
    new_answers
):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE tests
        SET answers = ?
        WHERE id = ?
        """, (
            new_answers,
            test_id
        ))

        await db.commit()


async def has_user_solved_test(user_id, test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT 1 FROM results
        WHERE user_id = ? AND test_id = ?
        """, (user_id, test_id))

        return await cursor.fetchone() is not None


# =========================
# RANKING
# =========================
async def get_ranking(test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT * FROM results
        WHERE test_id = ?
        ORDER BY score DESC, spent_time ASC
        """, (test_id,))

        return await cursor.fetchall()


# =========================
# TEST CONTROL
# =========================
async def activate_test(test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE tests
        SET is_active = 1
        WHERE id = ?
        """, (test_id,))

        await db.commit()


async def deactivate_test(test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE tests
        SET is_active = 0
        WHERE id = ?
        """, (test_id,))

        await db.commit()


async def set_test_time(test_id, start_time, end_time):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE tests
        SET start_time = ?, end_time = ?
        WHERE id = ?
        """, (start_time, end_time, test_id))

        await db.commit()


# =========================
# WATERMARK (GLOBAL)
# =========================
async def set_global_watermark(text):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE settings
        SET watermark_text = ?
        WHERE id = 1
        """, (text,))

        await db.commit()


async def remove_global_watermark():

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE settings
        SET watermark_text = NULL
        WHERE id = 1
        """)

        await db.commit()


async def get_global_watermark():

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT watermark_text
        FROM settings
        WHERE id = 1
        """)

        row = await cursor.fetchone()

        return row[0] if row else None


# =========================
# RESULT MESSAGE O‘CHIRISH
# =========================
async def remove_result_message(test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE tests
        SET result_message = NULL
        WHERE id = ?
        """, (test_id,))

        await db.commit()

# =========================
# RESULT MESSAGE SAQLASH
# =========================
async def set_result_message(
    test_id,
    text
):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE tests
        SET result_message = ?
        WHERE id = ?
        """, (
            text,
            test_id
        ))

        await db.commit()


async def get_result_message(test_id):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
                                  SELECT result_message
                                  FROM tests
                                  WHERE id = ?
                                  """, (test_id,))
        row = await cursor.fetchone()
        return row[0] if row else None


# =========================
# EDIT TEST NAME
# =========================
async def edit_test_name(
    test_id,
    new_name
):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""
        UPDATE tests
        SET test_name = ?
        WHERE id = ?
        """, (new_name, test_id))

        await db.commit()


# =========================
# ADD CERTIFICATE
# =========================
async def add_certificate(title, text_template, min_percent, template_path):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            INSERT INTO certificates (
                title,
                text_template,
                min_percent,
                template_path
            )
            VALUES (?, ?, ?, ?)
        """, (
            title,
            text_template,
            min_percent,
            template_path
        ))

        await db.commit()
        return cursor.lastrowid

# =========================
# CONNECT CERTIFICATE
# =========================
async def connect_certificate_to_test(

    certificate_id,
    test_id

):

    async with aiosqlite.connect(DB_NAME) as db:

        await db.execute("""

        INSERT INTO certificate_tests (

            certificate_id,
            test_id

        )

        VALUES (?, ?)

        """, (

            certificate_id,
            test_id

        ))

        await db.commit()


# =========================
# ALL CERTIFICATES
# =========================
async def get_all_certificates():

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""

        SELECT *

        FROM certificates

        ORDER BY id DESC

        """)

        return await cursor.fetchall()


# =========================
# CERTIFICATE TESTS
# =========================
async def get_certificate_tests(
    certificate_id
):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""

        SELECT
            tests.id,
            tests.test_name

        FROM certificate_tests

        JOIN tests
        ON certificate_tests.test_id = tests.id

        WHERE certificate_tests.certificate_id = ?

        """, (certificate_id,))

        return await cursor.fetchall()



# =========================
# GET CERTIFICATE BY TEST
# =========================
async def get_certificate_by_test(test_id):

    async with aiosqlite.connect(DB_NAME) as db:

        cursor = await db.execute("""
        SELECT
            certificates.id,
            certificates.title,
            certificates.text_template,
            certificates.min_percent,
            certificates.template_path

        FROM certificates

        JOIN certificate_tests
        ON certificates.id = certificate_tests.certificate_id

        WHERE certificate_tests.test_id = ?
        AND certificates.is_active = 1
        """, (test_id,))

        return await cursor.fetchone()


