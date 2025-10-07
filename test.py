import unittest
import decimal
from decimal import Decimal
import cinema  # make sure cinema.py is in the same folder

class TestCinemaModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cinema.create_database_and_tables()
        cls.conn = cinema.create_connection()
        cls.cursor = cls.conn.cursor()

    @classmethod
    def tearDownClass(cls):
        cls.cursor.close()
        cls.conn.close()

    def test_create_connection(self):
        """1) create_connection() returns a live connection"""
        self.assertIsNotNone(self.conn)
        self.assertTrue(self.conn.is_connected())

    def test_create_database_and_tables(self):
        """2) create_database_and_tables() creates core tables"""
        required = {'film','cinema','screen','showtime','users','bookings'}
        self.cursor.execute("SHOW TABLES")
        tables = {row[0].lower() for row in self.cursor.fetchall()}
        for tbl in required:
            self.assertIn(tbl, tables)

    def test_insert_and_retrieve_film(self):
        """3) Can insert a film and read it back"""
        title = "The Great Escape"
        self.cursor.execute("DELETE FROM Film WHERE title = %s", (title,))
        self.cursor.execute(
            "INSERT INTO Film (title, genre, age_rating, duration, description, actor) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (title, "Action", "PG-13", 120, "desc", "actor")
        )
        self.conn.commit()
        self.cursor.execute("SELECT title FROM Film WHERE title = %s", (title,))
        row = self.cursor.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], title)

    def test_login_invalid_credentials(self):
        """4) Wrong credentials yield no role"""
        self.cursor.execute(
            "SELECT role FROM Users WHERE username = %s AND password = %s",
            ("__no_user__", "wrong_pw")
        )
        self.assertIsNone(self.cursor.fetchone())

    def test_login_valid_credentials(self):
        """5) Valid credentials return a role"""
        username, password = "testuser1", "testpw"
        self.cursor.execute("DELETE FROM Users WHERE username = %s", (username,))
        self.cursor.execute(
            "INSERT INTO Users (username, password, role) VALUES (%s,%s,%s)",
            (username, password, "Booking Staff")
        )
        self.conn.commit()
        self.cursor.execute(
            "SELECT role FROM Users WHERE username = %s AND password = %s",
            (username, password)
        )
        row = self.cursor.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], "Booking Staff")

    def test_revenue_query(self):
        """6) SUM(total_price) from bookings is Decimal, int, float, or None"""
        self.cursor.execute("SELECT SUM(total_price) FROM Bookings")
        total = self.cursor.fetchone()[0]
        self.assertTrue(
            total is None or isinstance(total, (int, float, decimal.Decimal))
        )

    def test_top_movies_report_sorted(self):
        """7) Top-5 films by booking count come back in descending order"""
        self.cursor.execute(
            "SELECT show_id, COUNT(*) AS cnt FROM Bookings "
            "GROUP BY show_id ORDER BY cnt DESC LIMIT 5"
        )
        rows = self.cursor.fetchall()
        counts = [r[1] for r in rows]
        for i in range(len(counts)-1):
            self.assertGreaterEqual(counts[i], counts[i+1])

    def test_total_price_calculation(self):
        """
        8) total_price matches price * seat_count * multiplier,
           where multiplier = 1.0 for 'Lower Hall',
                              1.2 for 'Upper Gallery',
                              1.44 for 'VIP Seats'
        """
        self.cursor.execute(
            "SELECT show_id, total_price, seat_count, seating_category "
            "FROM Bookings LIMIT 1"
        )
        row = self.cursor.fetchone()
        self.assertIsNotNone(row)
        show_id, total_price, seat_count, category = row

        self.cursor.execute(
            "SELECT price FROM ShowTime WHERE show_id = %s", (show_id,)
        )
        price = self.cursor.fetchone()[0]

        mapping = {
            'Lower Hall':    Decimal('1.0'),
            'Upper Gallery': Decimal('1.2'),
            'VIP Seats':     Decimal('1.44'),
        }
        multiplier = mapping.get(category, Decimal('1.0'))

        expected = (Decimal(price) * Decimal(seat_count) * multiplier).quantize(Decimal('0.01'))
        actual   = Decimal(total_price).quantize(Decimal('0.01'))

        self.assertEqual(actual, expected)

class VerboseTestResult(unittest.TextTestResult):
    def addSuccess(self, test):
        super().addSuccess(test)
        print(f"{test.id().split('.')[-1]}: PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        print(f"{test.id().split('.')[-1]}: FAIL")

    def addError(self, test, err):
        super().addError(test, err)
        print(f"{test.id().split('.')[-1]}: ERROR")

if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite  = loader.loadTestsFromTestCase(TestCinemaModule)
    runner = unittest.TextTestRunner(resultclass=VerboseTestResult, verbosity=0)
    runner.run(suite)
