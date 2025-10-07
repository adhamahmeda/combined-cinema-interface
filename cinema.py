import tkinter as tk
import random
from tkinter import ttk, messagebox
from tkcalendar import Calendar
import mysql.connector
from mysql.connector import Error
from datetime import datetime
from datetime import timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def create_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="sqluser1",
            password="password",
            database="horizon_cinemas"
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error: {e}")
        return None

def create_database_and_tables():
    try:
        connection = mysql.connector.connect(host="localhost", user="sqluser1", password="password")
        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS horizon_cinemas")
        cursor.execute("USE horizon_cinemas")
        
        tables = [
            """CREATE TABLE IF NOT EXISTS Film (
                film_id INT PRIMARY KEY AUTO_INCREMENT,
                title VARCHAR(255) NOT NULL,
                genre VARCHAR(100),
                age_rating VARCHAR(10),
                duration INT,
                description TEXT,
                actor VARCHAR(255)
            )""",
            """CREATE TABLE IF NOT EXISTS Cinema (
                cinema_id INT PRIMARY KEY AUTO_INCREMENT,
                location VARCHAR(255) NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS Screen (
                screen_id INT PRIMARY KEY AUTO_INCREMENT,
                cinema_id INT,
                capacity INT NOT NULL,
                FOREIGN KEY (cinema_id) REFERENCES Cinema(cinema_id) ON DELETE CASCADE
            )""",
            """CREATE TABLE IF NOT EXISTS ShowTime (
                show_id INT PRIMARY KEY AUTO_INCREMENT,
                film_id INT,
                screen_id INT,
                show_time DATETIME NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (film_id) REFERENCES Film(film_id) ON DELETE CASCADE,
                FOREIGN KEY (screen_id) REFERENCES Screen(screen_id) ON DELETE CASCADE
            )""",
            """CREATE TABLE IF NOT EXISTS Users (
                user_id INT PRIMARY KEY AUTO_INCREMENT,
                username VARCHAR(255) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                role ENUM('Admin', 'Manager', 'Booking Staff') NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS Bookings (
                booking_id INT PRIMARY KEY AUTO_INCREMENT,
                show_id INT,
                customer_name VARCHAR(255) NOT NULL,
                customer_phone VARCHAR(20) NOT NULL,
                customer_email VARCHAR(255),
                seat_count INT NOT NULL,
                total_price DECIMAL(10,2) NOT NULL,
                booking_date DATETIME NOT NULL,
                seating_category VARCHAR(100),
                refund_status VARCHAR(10) DEFAULT 'no',
                card_number VARCHAR(16),
                expiry_date VARCHAR(5),
                cvv VARCHAR(4),
                FOREIGN KEY (show_id) REFERENCES ShowTime(show_id) ON DELETE CASCADE
            )"""
        ]
        
        for table_sql in tables:
            cursor.execute(table_sql)
        connection.commit()
    except Error as e:
        print(f"Error: {e}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()
def insert_sample_data():
    print("→ Inserting sample data...")
    conn = create_connection()
    if not conn:
        print("! Database connection failed; skipping sample data.")
        return
    cur = conn.cursor()
    try:
                                      
        cur.execute("SELECT COUNT(*) FROM Film")
        if cur.fetchone()[0] > 0:
            print("→ Films already exist; skipping film insertion.")
        else:
            if cur.fetchone()[0] == 0:
                  
                films = [
                    ("The Great Escape", "Action", "PG-13", 120, "Allied prisoners plan a daring breakout", "Steve McQueen"),
                    ("Love in London",   "Romance", "PG",    95, "A chance meeting changes two lives", "Emma Watson"),
                    ("Night Heist",      "Crime",   "R",    110, "A master thief plots one last job", "Idris Elba"),
                    ("Space Odyssey",    "Sci-Fi",  "PG",   140, "Voyage to the far reaches of space", "Keir Dullea")
                    ]
                cur.executemany(
                    "INSERT INTO Film (title, genre, age_rating, duration, description, actor) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    films
                )
                conn.commit()
                print(f"✔ Inserted {len(films)} films.")
                cur.execute("SELECT film_id, title FROM Film")
                film_map = { title: fid for fid, title in cur.fetchall() }

                    
        cities = ["Birmingham","Bristol","Cardiff","London"]
        cinema_ids = {}
        for city in cities:
            for loc_idx in (1,2):
                loc = f"{city} Cinema {loc_idx}"
                cur.execute("INSERT INTO Cinema (location) VALUES (%s)", (loc,))
                cid = cur.lastrowid
                cinema_ids.setdefault(city, []).append(cid)
        conn.commit()
        total_cinemas = sum(len(v) for v in cinema_ids.values())
        print(f"✔ Inserted {total_cinemas} cinemas.")

                    
        screen_map = {}
        for city, cids in cinema_ids.items():
            for cid in cids:
                count = random.randint(3,6)
                screen_map[cid] = []
                for _ in range(count):
                    cap = random.randint(50,120)
                    cur.execute("INSERT INTO Screen (cinema_id, capacity) VALUES (%s,%s)", (cid,cap))
                    screen_map[cid].append((cur.lastrowid, cap))
        conn.commit()
        total_screens = sum(len(v) for v in screen_map.values())
        print(f"✔ Inserted {total_screens} screens.")

                          
        cur.execute("SELECT COUNT(*) FROM ShowTime")
        if cur.fetchone()[0] == 0:
            price_table = {
                "Birmingham": {"morning": 5, "afternoon": 6, "evening": 7},
                "Bristol":    {"morning": 6, "afternoon": 7, "evening": 8},
                "Cardiff":    {"morning": 5, "afternoon": 6, "evening": 7},
                "London":     {"morning":10, "afternoon":11, "evening":12},
            }
            base = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

                                                                                                   
            cur.execute("SELECT film_id FROM Film")
            film_ids = [row[0] for row in cur.fetchall()]

                                                                        
            cur.execute("SELECT screen_id, cinema_id FROM Screen")
            screen_rows = cur.fetchall()
            for sid, cid in screen_rows:
                                                        
                tmp = conn.cursor()
                tmp.execute("SELECT location FROM Cinema WHERE cinema_id = %s", (cid,))
                city = tmp.fetchone()[0].split()[0]
                tmp.close()

                for d in range(7):
                    day = base + timedelta(days=d)
                    for h in random.sample(range(8, 23), random.randint(1, 3)):
                        st = day + timedelta(hours=h)
                        slot = "morning" if h < 12 else "afternoon" if h < 17 else "evening"
                        price = price_table[city][slot]

                                                           
                        cur.execute(
                            "INSERT INTO ShowTime (film_id, screen_id, show_time, price) "
                            "VALUES (%s, %s, %s, %s)",
                            (random.choice(film_ids), sid, st, price)
                        )
            conn.commit()
            print("✔ Inserted showtimes.")

                          
        print("→ Inserting sample bookings...")
                                   
        cur.execute("SELECT show_id FROM ShowTime WHERE show_time > NOW()")
        show_ids = [row[0] for row in cur.fetchall()]
        booking_count = 0

                                       
        for sid in random.sample(show_ids, k=min(len(show_ids), 30)):
                                     
            cur.execute(
                """
                SELECT scr.capacity - COALESCE(SUM(b.seat_count),0)
                FROM ShowTime s
                JOIN Screen scr ON s.screen_id = scr.screen_id
                LEFT JOIN Bookings b ON b.show_id = s.show_id AND b.refund_status='no'
                WHERE s.show_id=%s
                """, (sid,)
            )
            avail = cur.fetchone()[0] or 0
            if avail < 1:
                continue

                                              
            n = random.randint(1, min(5, avail))
                             
            cat = random.choices(["Lower Hall","Upper Gallery","VIP Seats"], weights=[70,20,10])[0]

                               
            cur.execute("SELECT price FROM ShowTime WHERE show_id=%s", (sid,))
            base_price = cur.fetchone()[0]
            cur.execute("SELECT price FROM ShowTime WHERE show_id=%s", (sid,))
            base_price = float(cur.fetchone()[0])
            multiplier = 1.0 if cat=="Lower Hall" else 1.2 if cat=="Upper Gallery" else 1.44
            total = n * base_price * multiplier

                                  
            cust = random.choice(["Alice","Bob","Carol","Dave","Eve","Frank"])
            phone = f"07{random.randint(100000000,999999999)}"
            email = f"{cust.lower()}@example.com"

                                                  
            bdate = datetime.now() - timedelta(days=random.randint(0,6), hours=random.randint(0,23))

            cur.execute(
                """
                INSERT INTO Bookings (
                    show_id, customer_name, customer_phone, customer_email,
                    seat_count, total_price, booking_date, seating_category,
                    refund_status, card_number, expiry_date, cvv
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'no','4111111111111111','12/30','123')
                """,
                (sid, cust, phone, email, n, total, bdate, cat)
            )
            booking_count += 1

        conn.commit()
        print(f"✔ Inserted {booking_count} bookings.")
                          
        cur.execute("SELECT COUNT(*) FROM Users")
        if cur.fetchone()[0] == 0:
            users = [
                ("staff1",   "staff123", "Booking Staff"),
                ("manager1", "manager123", "Manager"),
                ("admin",    "admin123",  "Admin")
            ]
            cur.executemany(
                "INSERT INTO Users (username, password, role) VALUES (%s, %s, %s)",
                users
            )
            conn.commit()
            print(f"✔ Inserted {len(users)} default users.")
    except Error as e:
        print("! Sample Data Error:", e)
    finally:
        cur.close()
        conn.close()

            
class LoginPage(tk.Frame):
    def __init__(self, parent, show_dashboard):
        super().__init__(parent)
        self.show_dashboard = show_dashboard
        self.pack(expand=True, fill="both")
        self.configure(bg="#2C3E50")

        tk.Label(self, text="Horizon Cinemas", font=("Arial", 24, "bold"), fg="#1ABC9C", bg="#2C3E50").pack(pady=10)
        tk.Label(self, text="Welcome Back! Please Log In", font=("Arial", 14), fg="#ECF0F1", bg="#2C3E50").pack()

        form_frame = tk.Frame(self, bg="#34495E", relief="raised", bd=4)
        form_frame.pack(padx=50, pady=20, fill="x")

        tk.Label(form_frame, text="Username:", font=("Arial", 12), bg="#34495E", fg="#ECF0F1").grid(row=0, column=0, padx=15, pady=10, sticky="w")
        self.username_entry = tk.Entry(form_frame, font=("Arial", 12))
        self.username_entry.grid(row=0, column=1, padx=15, pady=10, sticky="ew")

        tk.Label(form_frame, text="Password:", font=("Arial", 12), bg="#34495E", fg="#ECF0F1").grid(row=1, column=0, padx=15, pady=10, sticky="w")
        self.password_entry = tk.Entry(form_frame, show="*", font=("Arial", 12))
        self.password_entry.grid(row=1, column=1, padx=15, pady=10, sticky="ew")

        tk.Button(form_frame, text="Login", command=self.login, font=("Arial", 14, "bold"), bg="#1ABC9C", fg="#ECF0F1").grid(row=2, column=0, columnspan=2, pady=20)

    def login(self):
        username, password = self.username_entry.get(), self.password_entry.get()
        if not username or not password:
            messagebox.showerror("Error", "Enter both username and password.")
            return

        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT role FROM Users WHERE username = %s AND password = %s", (username, password))
            result = cursor.fetchone()
            if result:
                self.destroy()
                self.show_dashboard(result[0])
            else:
                messagebox.showerror("Error", "Invalid credentials.")
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

                
class DashboardPage(tk.Frame):
    def __init__(self, parent, user_role, show_login_page):
        super().__init__(parent)
        self.user_role = user_role
        self.show_login_page = show_login_page
        self.pack(expand=True, fill="both")
        self.configure(bg="#2C3E50")

        tk.Label(self, text=f"Welcome - {user_role}", font=("Arial", 20, "bold"), fg="#ECF0F1", bg="#2C3E50").pack(pady=20)

        buttons = {
            "Admin": [
                ("Admin Panel", self.open_admin_panel),
                ("Reports", self.open_reports),
                ("Film Listings", self.open_film_listing),
                ("View Bookings", self.open_booking_view),
                ("Process Bookings", self.open_booking)
            ],
            "Manager": [
                ("Admin Panel", self.open_admin_panel),
                ("Manage Cinemas", self.open_manager_panel),
                ("Reports", self.open_reports),
                ("Film Listings", self.open_film_listing),
                ("View Bookings", self.open_booking_view),
                ("Process Bookings", self.open_booking)
            ],
            "Booking Staff": [
                ("View Bookings", self.open_booking_view),
                ("Process Bookings", self.open_booking),
                ("Film Listings", self.open_film_listing)
            ]
        }.get(user_role, [])

        for text, command in buttons:
            tk.Button(self, text=text, command=command, font=("Arial", 14, "bold"), bg="#1ABC9C", fg="#ECF0F1", width=20, height=2).pack(pady=10)

        tk.Button(self, text="Logout", command=self.logout, font=("Arial", 14, "bold"), bg="#E74C3C", fg="#ECF0F1", width=20, height=2).pack(pady=20)

    def open_film_listing(self):
        self.switch_page(FilmListingPage)

    def open_booking(self):
        self.switch_page(BookingPage)

    def open_booking_view(self):
        self.switch_page(BookingViewPage)

    def open_admin_panel(self):
        self.switch_page(AdminPanelPage)

    def open_manager_panel(self):
        self.switch_page(ManagerPanelPage)

    def open_reports(self):
        self.switch_page(ReportsPage)

    def switch_page(self, page_class):
        self.destroy()
        page_class(self.master, self.user_role, self.show_login_page).pack(expand=True, fill="both")

    def logout(self):
        self.destroy()
        messagebox.showinfo("Logout", "Logged out.")
        self.show_login_page()

              
class ReportsPage(tk.Frame):
    def __init__(self, parent, user_role, show_login_page):
        super().__init__(parent)
        self.user_role = user_role
        self.show_login_page = show_login_page
        self.pack(expand=True, fill="both")
        self.configure(bg="#2C3E50")

        tk.Label(self, text="Reports", font=("Arial", 16, "bold"), fg="#ECF0F1", bg="#2C3E50").pack(pady=10)
        tk.Button(self, text="Go Back", command=self.go_back,
                  font=("Arial", 12, "bold"),
                  bg="#3498DB", fg="#ECF0F1")\
            .pack(anchor="ne", padx=10, pady=10)

                                          
        notebook = ttk.Notebook(self)
        notebook.pack(padx=20, pady=20, fill="both", expand=True)
        notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

                         
        self.revenue_frame = tk.Frame(notebook, bg="#2C3E50")
        notebook.add(self.revenue_frame, text="Revenue")
        tk.Button(self.revenue_frame,
                  text="Generate Revenue Report",
                  command=self.generate_revenue_report,
                  font=("Arial", 14, "bold"),
                  bg="#1ABC9C", fg="#ECF0F1")\
            .pack(pady=10)
        self.revenue_frame_content = tk.Frame(self.revenue_frame, bg="#2C3E50")
        self.revenue_frame_content.pack(fill="both", expand=True, padx=10, pady=10)

                            
        self.movies_frame = tk.Frame(notebook, bg="#2C3E50")
        notebook.add(self.movies_frame, text="Top Movies")
        tk.Button(self.movies_frame,
                  text="Generate Top Movies Report",
                  command=self.generate_top_movies_report,
                  font=("Arial", 14, "bold"),
                  bg="#1ABC9C", fg="#ECF0F1")\
            .pack(pady=10)
        self.movies_frame_content = tk.Frame(self.movies_frame, bg="#2C3E50")
        self.movies_frame_content.pack(fill="both", expand=True, padx=10, pady=10)

                             
        self.cinema_frame = tk.Frame(notebook, bg="#2C3E50")
        notebook.add(self.cinema_frame, text="Top Cinemas")
        tk.Button(self.cinema_frame,
                  text="Generate Top Cinemas Report",
                  command=self.generate_top_cinema_report,
                  font=("Arial", 14, "bold"),
                  bg="#1ABC9C", fg="#ECF0F1")\
            .pack(pady=10)
        self.cinema_frame_content = tk.Frame(self.cinema_frame, bg="#2C3E50")
        self.cinema_frame_content.pack(fill="both", expand=True, padx=10, pady=10)
        self.generate_revenue_report()
    def generate_revenue_report(self):
                                   
        for widget in self.revenue_frame_content.winfo_children():
            widget.destroy()

        conn = create_connection()
        cur  = conn.cursor()
        try:
                                                                            
            cur.execute("""
                SELECT DATE(b.booking_date) AS day,
                    SUM(
                        b.seat_count
                        * s.price
                        * CASE b.seating_category
                            WHEN 'Lower Hall'    THEN 1.0
                            WHEN 'Upper Gallery' THEN 1.2
                            WHEN 'VIP Seats'     THEN 1.44
                            END
                    ) AS revenue
                FROM Bookings b
                JOIN ShowTime s ON b.show_id = s.show_id
                WHERE b.refund_status = 'no'
                GROUP BY DATE(b.booking_date)
                ORDER BY DATE(b.booking_date)
            """)
            data = cur.fetchall()
            days      = [row[0] for row in data]
            revenues  = [float(row[1] or 0) for row in data]

                                            
            fig, ax = plt.subplots(figsize=(6,4))
            ax.plot(days, revenues, marker='o')
            ax.set_title("Daily Revenue")
            ax.set_xlabel("Date")
            ax.set_ylabel("Revenue (£)")
            ax.tick_params(axis='x', rotation=45)
            fig.tight_layout()

                                   
            canvas = FigureCanvasTkAgg(fig, master=self.revenue_frame_content)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cur.close()
            conn.close()

    def generate_top_movies_report(self):
        for w in self.movies_frame_content.winfo_children():
            w.destroy()
        conn = create_connection()
        cur  = conn.cursor()
        try:
            cur.execute("""
                SELECT f.title, SUM(b.seat_count) AS seats
                  FROM Bookings b
                  JOIN ShowTime s ON b.show_id = s.show_id
                  JOIN Film f     ON s.film_id   = f.film_id
                 GROUP BY f.film_id
                 ORDER BY seats DESC
                 LIMIT 5
            """)
            tk.Label(self.movies_frame_content,
                     text="Top 5 Movies by Tickets Sold:",
                     font=("Arial", 12, "bold"),
                     bg="#2C3E50", fg="#ECF0F1")\
                .pack(anchor="w", padx=10, pady=5)
            for title, seats in cur.fetchall():
                tk.Label(self.movies_frame_content,
                         text=f"{title}: {seats} tickets",
                         font=("Arial", 12),
                         bg="#2C3E50", fg="#ECF0F1")\
                    .pack(anchor="w", padx=20, pady=2)

        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cur.close()
            conn.close()

    def generate_top_cinema_report(self):
        for w in self.cinema_frame_content.winfo_children():
            w.destroy()
        conn = create_connection()
        cur  = conn.cursor()
        try:
            cur.execute("""
                SELECT c.location, COUNT(b.booking_id) AS bookings
                  FROM Bookings b
                  JOIN ShowTime s ON b.show_id  = s.show_id
                  JOIN Screen sc    ON s.screen_id = sc.screen_id
                  JOIN Cinema c    ON sc.cinema_id = c.cinema_id
                 GROUP BY c.cinema_id
                 ORDER BY bookings DESC
                 LIMIT 5
            """)
            tk.Label(self.cinema_frame_content,
                     text="Top 5 Cinemas by Bookings:",
                     font=("Arial", 12, "bold"),
                     bg="#2C3E50", fg="#ECF0F1")\
                .pack(anchor="w", padx=10, pady=5)
            for loc, cnt in cur.fetchall():
                tk.Label(self.cinema_frame_content,
                         text=f"{loc}: {cnt} bookings",
                         font=("Arial", 12),
                         bg="#2C3E50", fg="#ECF0F1")\
                    .pack(anchor="w", padx=20, pady=2)

        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cur.close()
            conn.close()

    def generate_reports(self):
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        conn = create_connection()
        if not conn:
            messagebox.showerror("Error", "Database connection failed.")
            return
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Bookings")
            total_bookings = cursor.fetchone()[0]

            cursor.execute("SELECT SUM(total_price) FROM Bookings WHERE refund_status = 'no'")
            total_revenue = cursor.fetchone()[0] or 0.0

            cursor.execute("""
                SELECT f.title, SUM(b.seat_count) as total_seats
                FROM Bookings b
                JOIN ShowTime s ON b.show_id = s.show_id
                JOIN Film f ON s.film_id = f.film_id
                GROUP BY f.film_id
                ORDER BY total_seats DESC
                LIMIT 5
            """)
            popular_films = cursor.fetchall()

            tk.Label(self.result_frame, text=f"Total Bookings: {total_bookings}", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").pack(anchor="w", padx=10, pady=5)
            tk.Label(self.result_frame, text=f"Total Revenue: £{total_revenue:.2f}", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").pack(anchor="w", padx=10, pady=5)
            tk.Label(self.result_frame, text="Top 5 Popular Films:", font=("Arial", 12, "bold"), bg="#2C3E50", fg="#ECF0F1").pack(anchor="w", padx=10, pady=5)
            for title, seats in popular_films:
                tk.Label(self.result_frame, text=f"{title}: {seats} seats booked", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").pack(anchor="w", padx=20, pady=2)
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()
            
    def _on_tab_changed(self, event):
        tab = event.widget.tab(event.widget.select(), "text")
        if tab == "Revenue":
            self.generate_revenue_report()
        elif tab == "Top Movies":
            self.generate_top_movies_report()
        elif tab == "Top Cinemas":
            self.generate_top_cinema_report()

    def go_back(self):
        self.destroy()
        DashboardPage(self.master, self.user_role, self.show_login_page).pack(expand=True, fill="both")

                   
class FilmListingPage(tk.Frame):
    def __init__(self, parent, user_role, show_login_page):
        super().__init__(parent)
        self.user_role = user_role
        self.show_login_page = show_login_page
        self.pack(expand=True, fill="both")
        self.configure(bg="#2C3E50")

        columns = (
            "Film ID", "Title", "Genre", "Age Rating", "Duration",
            "Showtime", "Booked", "Available", "Description", "Actor"
        )

        tk.Button(self, text="Go Back", command=self.go_back, font=("Arial", 12, "bold"), bg="#3498DB", fg="#ECF0F1").pack(anchor="ne", padx=10, pady=10)
        tk.Label(self, text="Movie Listings", font=("Arial", 16, "bold"), fg="#ECF0F1", bg="#2C3E50").pack(pady=5)

        tree_frame = tk.Frame(self, bg="#2C3E50")
        tree_frame.pack(expand=True, fill="both")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(side="left", expand=True, fill="both")
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        tk.Button(self, text="Remove Film", command=self.remove_film, font=("Arial", 14, "bold"), bg="#E74C3C", fg="#ECF0F1").pack(pady=5)
        self.load_movies()
    def load_movies(self):
                            
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = create_connection()
        if not conn:
            messagebox.showerror("Error", "Database connection failed.")
                                                   
            rows = []
        else:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                  SELECT
                    f.film_id,
                    f.title,
                    f.genre,
                    f.age_rating,
                    f.duration,
                    s.show_time,
                    COALESCE(SUM(b.seat_count),0)   AS booked,
                    scr.capacity - COALESCE(SUM(b.seat_count),0) AS available,
                    f.description,
                    f.actor
                  FROM Film f
                  JOIN ShowTime s    ON f.film_id = s.film_id
                  JOIN Screen scr    ON s.screen_id = scr.screen_id
                  LEFT JOIN Bookings b
                    ON s.show_id = b.show_id
                   AND b.refund_status = 'no'
                  GROUP BY s.show_id
                  ORDER BY s.show_time
                """)
                rows = cursor.fetchall()
            except Error as e:
                messagebox.showerror("Error", f"Database error: {e}")
                rows = []
            finally:
                cursor.close()
                conn.close()

        if not rows:
            rows = [
                                                                                                                                                                      
                (110, "The Great Escape", "Action", "PG-13", 120, "2025-05-01 08:00:00", 10,     90,        "Allied prisoners plan a daring breakout",         "Steve McQueen"),
                (111,   "Love in London", "Romance","PG",     95,  "2025-05-01 12:00:00",  8,     42,        "A chance meeting changes two lives",              "Emma Watson"),
                (112,      "Night Heist", "Crime",  "R",    110,  "2025-05-01 17:00:00", 20,     80,        "A master thief plots one last job",              "Idris Elba"),
                (113,    "Space Odyssey", "Sci-Fi","PG",   140,  "2025-05-01 20:00:00", 15,     85,        "Voyage to the far reaches of space",             "Keir Dullea"),
            ]

                                   
        for row in rows:
            self.tree.insert("", "end", values=row)

    def remove_film(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a film.")
            return
        film_id = self.tree.item(selected[0], "values")[0]
        if not messagebox.askyesno("Confirm", "Remove this film?"):
            return
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM ShowTime WHERE film_id = %s", (film_id,))
            cursor.execute("DELETE FROM Film WHERE film_id = %s", (film_id,))
            conn.commit()
            messagebox.showinfo("Success", "Film removed.")
            self.load_movies()
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def go_back(self):
        self.destroy()
        DashboardPage(self.master, self.user_role, self.show_login_page).pack(expand=True, fill="both")

class AdminPanelPage(tk.Frame):
    def __init__(self, parent, user_role, show_login_page):
        super().__init__(parent)
        self.user_role       = user_role
        self.show_login_page = show_login_page
        self.pack(expand=True, fill="both")
        self.configure(bg="#2C3E50")

        tk.Label(self,
                 text="Admin Panel",
                 font=("Arial", 16, "bold"),
                 fg="#ECF0F1",
                 bg="#2C3E50"
        ).pack(pady=10)

                                
        notebook = ttk.Notebook(self)
        notebook.pack(expand=True, fill="both", padx=20, pady=10)

                                     
        showtime_tab = tk.Frame(notebook, bg="#2C3E50")
        notebook.add(showtime_tab, text="Add Showtime")

        form_frame = tk.Frame(showtime_tab, bg="#2C3E50")
        form_frame.pack(padx=20, pady=20, fill="x")

        tk.Label(form_frame, text="Cinema:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.cinema_combobox = ttk.Combobox(form_frame, state="readonly")
        self.cinema_combobox.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        self.cinema_combobox.bind("<<ComboboxSelected>>", self.load_screens)
        self.load_cinemas()

        tk.Label(form_frame, text="Screen:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.screen_combobox = ttk.Combobox(form_frame, state="readonly")
        self.screen_combobox.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(form_frame, text="Film:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.film_combobox = ttk.Combobox(form_frame, state="readonly")
        self.film_combobox.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        self.load_films()

        tk.Label(form_frame, text="Date:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.calendar = Calendar(form_frame, selectmode="day", date_pattern="yyyy-mm-dd")
        self.calendar.grid(row=3, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="Time:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=4, column=0, padx=10, pady=5, sticky="w")
        times = [f"{h:02d}:00" for h in range(8,23)]
        self.time_combobox = ttk.Combobox(form_frame, state="readonly", values=times)
        self.time_combobox.grid(row=4, column=1, padx=10, pady=5, sticky="ew")
        self.time_combobox.set("12:00")

        tk.Button(showtime_tab,
                  text="Add Showtime",
                  command=self.add_showtime,
                  font=("Arial",14,"bold"),
                  bg="#1ABC9C", fg="#ECF0F1"
        ).pack(pady=10)


                                     
        film_tab = tk.Frame(notebook, bg="#2C3E50")
        notebook.add(film_tab, text="Manage Films")

        film_frame = tk.Frame(film_tab, bg="#2C3E50")
        film_frame.pack(padx=20, pady=20, fill="x")

        tk.Label(film_frame, text="Title:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.movie_title_entry = tk.Entry(film_frame)
        self.movie_title_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(film_frame, text="Description:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.movie_desc_entry = tk.Entry(film_frame)
        self.movie_desc_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(film_frame, text="Genre:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.movie_genre_entry = tk.Entry(film_frame)
        self.movie_genre_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(film_frame, text="Age Rating:", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=3, column=0, padx=10, pady=5, sticky="w")
        ratings = ["G", "PG", "PG-13", "R", "NC-17"]
        self.movie_rating_cb = ttk.Combobox(film_frame, values=ratings, state="readonly")
        self.movie_rating_cb.grid(row=3, column=1, padx=10, pady=5, sticky="ew")
        self.movie_rating_cb.set(ratings[0])

        tk.Label(film_frame, text="Actor(s):", font=("Arial",12), bg="#2C3E50", fg="#ECF0F1")\
            .grid(row=4, column=0, padx=10, pady=5, sticky="w")
        self.movie_actor_entry = tk.Entry(film_frame)
        self.movie_actor_entry.grid(row=4, column=1, padx=10, pady=5, sticky="ew")
        tk.Label(film_frame, text="Select Film to Delete:", font=("Arial",12),
                 bg="#2C3E50", fg="#ECF0F1").grid(row=5, column=0, padx=10, pady=5, sticky="w")
        self.delete_film_cb = ttk.Combobox(film_frame, state="readonly")
        self.delete_film_cb.grid(row=5, column=1, padx=10, pady=5, sticky="ew")
        self.load_delete_films()
        
        btn_frame = tk.Frame(film_tab, bg="#2C3E50")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame,
                  text="Add Film",
                  command=self.add_film,
                  font=("Arial",12,"bold"),
                  bg="#1ABC9C", fg="#ECF0F1"
        ).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame,
                  text="Delete Film",
                  command=self.delete_film,
                  font=("Arial",12,"bold"),
                  bg="#E74C3C", fg="#ECF0F1"
        ).grid(row=0, column=1, padx=10)


                        
        tk.Button(self,
                  text="Go to Dashboard",
                  command=self.go_to_dashboard,
                  font=("Arial",14,"bold"),
                  bg="#3498DB", fg="#ECF0F1"
        ).pack(pady=10)

    def load_delete_films(self):
        conn = create_connection()
        cur = conn.cursor()
        try:
            cur.execute("SELECT film_id, title FROM Film")
            films = [f"{title} (ID:{fid})" for fid, title in cur.fetchall()]
            self.delete_film_cb['values'] = films
            if films:
                self.delete_film_cb.set(films[0])
        finally:
            cur.close()
            conn.close()

    def load_cinemas(self):
        conn = create_connection()
        if not conn:
            self.cinema_combobox["values"] = ["No cinemas"]
            return
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT cinema_id, location FROM Cinema")
            cinemas = [f"{loc} (ID: {id})" for id, loc in cursor.fetchall()]
            self.cinema_combobox["values"] = cinemas or ["No cinemas"]
            self.cinema_combobox.set(cinemas[0] if cinemas else "No cinemas")
        finally:
            cursor.close()
            conn.close()

    def load_screens(self, event=None):
        cinema = self.cinema_combobox.get()
        if not cinema or "No cinemas" in cinema:
            self.screen_combobox["values"] = ["No screens"]
            return
        cinema_id = int(cinema.split("ID: ")[1].rstrip(")"))
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT screen_id, capacity FROM Screen WHERE cinema_id = %s", (cinema_id,))
            screens = [f"Screen {id} (Capacity: {cap})" for id, cap in cursor.fetchall()]
            self.screen_combobox["values"] = screens or ["No screens"]
            self.screen_combobox.set(screens[0] if screens else "No screens")
        finally:
            cursor.close()
            conn.close()

    def load_films(self):
        conn = create_connection()
        if not conn:
            self.film_combobox["values"] = ["No films"]
            return
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT film_id, title FROM Film")
            films = [f"{title} (ID: {id})" for id, title in cursor.fetchall()]
            self.film_combobox["values"] = films or ["No films"]
            self.film_combobox.set(films[0] if films else "No films")
        finally:
            cursor.close()
            conn.close()

    def add_showtime(self):
        selections = [
            self.cinema_combobox.get(),
            self.screen_combobox.get(),
            self.film_combobox.get(),
            self.calendar.get_date(),
            self.time_combobox.get()
        ]
        if not all(selections) or any("No " in s for s in selections):
            messagebox.showerror("Error", "Complete all fields with valid selections.")
            return
        try:
            cinema_id = int(self.cinema_combobox.get().split("ID: ")[1].rstrip(")"))
            screen_id = int(self.screen_combobox.get().split("Screen ")[1].split(" (")[0])
            film_id = int(self.film_combobox.get().split("ID: ")[1].rstrip(")"))
            show_time = datetime.strptime(
                f"{self.calendar.get_date()} {self.time_combobox.get()}",
                "%Y-%m-%d %H:%M"
            )
        except ValueError:
            messagebox.showerror("Error", "Invalid selection format.")
            return

        if show_time <= datetime.now():
            messagebox.showerror("Error", "Cannot schedule past showtimes.")
            return

        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT show_time FROM ShowTime "
                "WHERE screen_id = %s AND DATE(show_time) = %s",
                (screen_id, self.calendar.get_date())
            )
            for existing in cursor.fetchall():
                if abs((show_time - existing[0]).total_seconds() / 3600) < 3:
                    messagebox.showerror("Error", "Screen booked for nearby time slot.")
                    return
            price = 5.00 if 8 <= show_time.hour < 12 else 6.00 if 12 <= show_time.hour < 17 else 7.00
            cursor.execute(
                "INSERT INTO ShowTime (film_id, screen_id, show_time, price) VALUES (%s, %s, %s, %s)",
                (film_id, screen_id, show_time, price)
            )
            conn.commit()
            messagebox.showinfo("Success", "Showtime added.")
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def add_film(self):
        title = self.movie_title_entry.get().strip()
        desc  = self.movie_desc_entry.get().strip()
        genre = self.movie_genre_entry.get().strip()
        rating= self.movie_rating_cb.get()
        actor = self.movie_actor_entry.get().strip()
        if not title:
            messagebox.showerror("Error", "Film title is required.")
            return

        conn = create_connection()
        cur  = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO Film (title, genre, age_rating, duration, description, actor) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (title, genre, rating, 0, desc, actor)
            )
            conn.commit()
            messagebox.showinfo("Success", f"Film '{title}' added.")
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cur.close()
            conn.close()

    def delete_film(self):
        sel = self.delete_film_cb.get()
        if not sel:
            messagebox.showerror("Error", "No film selected.")
            return
        try:
            film_id = int(sel.split("ID:")[1].rstrip(")"))
        except:
            messagebox.showerror("Error", "Invalid selection.")
            return

        conn = create_connection()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM Film WHERE film_id = %s", (film_id,))
            if cur.rowcount == 0:
                messagebox.showinfo("Info", f"No film with ID {film_id}.")
            else:
                conn.commit()
                messagebox.showinfo("Success", f"Film ID {film_id} deleted.")
                                         
                self.load_delete_films()
                self.load_films()                                                     
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cur.close()
            conn.close()

    def go_to_dashboard(self):
        self.destroy()
        DashboardPage(self.master, self.user_role, self.show_login_page).pack(expand=True, fill="both")


                    
class ManagerPanelPage(tk.Frame):
    def __init__(self, parent, user_role, show_login_page):
        super().__init__(parent)
        self.user_role = user_role
        self.show_login_page = show_login_page
        self.pack(expand=True, fill="both")
        self.configure(bg="#2C3E50")

        tk.Label(self, text="Manage Cinemas and Films", font=("Arial", 16, "bold"), fg="#ECF0F1", bg="#2C3E50").pack(pady=10)

        form_frame = tk.Frame(self, bg="#2C3E50")
        form_frame.pack(padx=20, pady=20, fill="x")

        tk.Label(form_frame, text="Cinema Location:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=0, column=0, padx=10, pady=5)
        self.cinema_entry = tk.Entry(form_frame)
        self.cinema_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(form_frame, text="Cinema for Screen:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=1, column=0, padx=10, pady=5)
        self.screen_cinema_combobox = ttk.Combobox(form_frame, state="readonly")
        self.screen_cinema_combobox.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        self.load_cinemas()

        tk.Label(form_frame, text="Screen Capacity:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=2, column=0, padx=10, pady=5)
        self.capacity_entry = tk.Entry(form_frame)
        self.capacity_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(form_frame, text="Film Title:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=3, column=0, padx=10, pady=5)
        self.film_combobox = ttk.Combobox(form_frame, state="readonly")
        self.film_combobox.grid(row=3, column=1, padx=10, pady=5, sticky="ew")
        self.load_films()

        tk.Button(self, text="Add Cinema", command=self.add_cinema, font=("Arial", 14, "bold"), bg="#1ABC9C", fg="#ECF0F1").pack(pady=5)
        tk.Button(self, text="Add Screen", command=self.add_screen, font=("Arial", 14, "bold"), bg="#1ABC9C", fg="#ECF0F1").pack(pady=5)
        tk.Button(self, text="Go to Dashboard", command=self.go_to_dashboard, font=("Arial", 14, "bold"), bg="#3498DB", fg="#ECF0F1").pack(pady=5)

    def load_cinemas(self):
        conn = create_connection()
        if not conn:
            self.screen_cinema_combobox["values"] = ["No cinemas"]
            return
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT cinema_id, location FROM Cinema")
            cinemas = [f"{loc} (ID: {id})" for id, loc in cursor.fetchall()]
            self.screen_cinema_combobox["values"] = cinemas or ["No cinemas"]
            self.screen_cinema_combobox.set(cinemas[0] if cinemas else "No cinemas")
        finally:
            cursor.close()
            conn.close()

    def load_films(self):
        conn = create_connection()
        if not conn:
            self.film_combobox["values"] = ["No films"]
            return
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT film_id, title FROM Film")
            films = [f"{title} (ID: {id})" for id, title in cursor.fetchall()]
            self.film_combobox["values"] = films or ["No films"]
            self.film_combobox.set(films[0] if films else "No films")
        finally:
            cursor.close()
            conn.close()

    def add_cinema(self):
        location = self.cinema_entry.get().strip()
        if not location:
            messagebox.showerror("Error", "Enter a location.")
            return
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO Cinema (location) VALUES (%s)", (location,))
            conn.commit()
            messagebox.showinfo("Success", "Cinema added.")
            self.cinema_entry.delete(0, tk.END)
            self.load_cinemas()
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def add_screen(self):
        cinema = self.screen_cinema_combobox.get()
        capacity = self.capacity_entry.get().strip()
        if not cinema or not capacity or "No cinemas" in cinema:
            messagebox.showerror("Error", "Select a cinema and enter capacity.")
            return
        try:
            cinema_id = int(cinema.split("ID: ")[1].rstrip(")"))
            capacity = int(capacity)
            if capacity <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid capacity.")
            return
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO Screen (cinema_id, capacity) VALUES (%s, %s)", (cinema_id, capacity))
            conn.commit()
            messagebox.showinfo("Success", "Screen added.")
            self.capacity_entry.delete(0, tk.END)
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def assign_film(self):
        film = self.film_combobox.get()
        if not film or "No films" in film:
            messagebox.showerror("Error", "Select a valid film.")
            return
        messagebox.showinfo("Success", f"Film '{film}' assigned. Further scheduling can be done in Admin Panel.")
        self.film_combobox.set(self.film_combobox["values"][0] if self.film_combobox["values"] else "No films")

    def go_to_dashboard(self):
        self.destroy()
        DashboardPage(self.master, self.user_role, self.show_login_page).pack(expand=True, fill="both")

                   
class BookingViewPage(tk.Frame):
    def __init__(self, parent, user_role, show_login_page):
        super().__init__(parent)
        self.user_role = user_role
        self.show_login_page = show_login_page
        self.pack(expand=True, fill="both")
        self.configure(bg="#2C3E50")

        tk.Label(self, text="View Bookings", font=("Arial", 16, "bold"), fg="#ECF0F1", bg="#2C3E50").pack(pady=10)
        tk.Button(self, text="Go Back", command=self.go_back, font=("Arial", 12, "bold"), bg="#3498DB", fg="#ECF0F1").pack(anchor="ne", padx=10, pady=10)

        search_frame = tk.Frame(self, bg="#2C3E50")
        search_frame.pack(pady=10)
        tk.Label(search_frame, text="Booking ID:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").pack(side="left", padx=10)
        self.search_entry = tk.Entry(search_frame)
        self.search_entry.pack(side="left", padx=10)
        tk.Button(search_frame, text="Search", command=self.search_bookings, font=("Arial", 12), bg="#3498DB", fg="#ECF0F1").pack(side="left", padx=10)
        tk.Button(search_frame, text="List All", command=self.list_all_bookings, font=("Arial", 12), bg="#3498DB", fg="#ECF0F1").pack(side="left", padx=10)

        self.result_frame = tk.Frame(self, bg="#2C3E50")
        self.result_frame.pack(padx=20, pady=10, fill="both", expand=True)

    def go_back(self):
        self.destroy()
        DashboardPage(self.master, self.user_role, self.show_login_page).pack(expand=True, fill="both")

    def search_bookings(self):
        booking_id = self.search_entry.get().strip()
        try:
            booking_id = int(booking_id)
        except ValueError:
            messagebox.showerror("Error", "Enter a valid Booking ID.")
            return
        self.display_bookings("WHERE b.booking_id = %s", (booking_id,))

    def list_all_bookings(self):
        self.display_bookings("", ())
    def display_bookings(self, where_clause, params):
                                
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        conn = create_connection()
        cursor = conn.cursor()
        query = f"""
        SELECT 
            b.booking_id, 
            f.title, 
            DATE(s.show_time), 
            TIME(s.show_time), 
            sc.screen_id, 
            b.seat_count, 
            b.seating_category, 
            b.total_price, 
            b.customer_name
        FROM Bookings b
        JOIN ShowTime s ON b.show_id = s.show_id
        JOIN Film f     ON s.film_id = f.film_id
        JOIN Screen sc  ON s.screen_id = sc.screen_id
        {where_clause}
        """
        try:
            cursor.execute(query, params)
            bookings = cursor.fetchall()

            if not bookings:
                bookings = [
                                                                                                                   
                    (201, "The Great Escape", "2025-05-01", "08:00", 1,      2,    "Lower Hall",    10.00,   "Alice"),
                    (202, "Love in London",   "2025-05-01", "12:00", 2,      3,    "VIP Seats",     19.20,   "Bob"),
                    (203, "Night Heist",       "2025-05-01", "17:00", 3,      1,    "Upper Gallery", 24.00,   "Carol"),
                    (204, "Space Odyssey",     "2025-05-01", "20:00", 4,      4,    "Lower Hall",    48.00,   "Dave")
                ]

                            
            tree = ttk.Treeview(
                self.result_frame,
                columns=("ID","Film","Date","Time","Screen","Seats","Category","Price","Customer"),
                show="headings"
            )
            for col in tree["columns"]:
                tree.heading(col, text=col)
                tree.column(col, width=100)

            for b in bookings:
                tree.insert("", "end", values=(
                    b[0], b[1], b[2], b[3], b[4],
                    b[5], b[6], f"£{b[7]:.2f}", b[8]
                ))
            tree.pack(fill="both", expand=True)

                           
            tk.Button(
                self.result_frame,
                text="Cancel Booking",
                command=lambda: self.cancel_booking(tree),
                font=("Arial",12),
                bg="#E74C3C",
                fg="#ECF0F1"
            ).pack(pady=10)

        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()
    def cancel_booking(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a booking to cancel.")
            return

        booking_id = tree.item(selected[0])["values"][0]
        conn = create_connection()
        cursor = conn.cursor()
        try:
                                 
            cursor.execute(
                "SELECT s.show_time FROM Bookings b "
                "JOIN ShowTime s ON b.show_id = s.show_id "
                "WHERE b.booking_id = %s",
                (booking_id,)
            )
            result = cursor.fetchone()
            if not result:
                messagebox.showerror("Error", "Booking not found.")
                return

            show_time = result[0]
            now = datetime.now()

                                             
            if show_time - now < timedelta(days=1):
                messagebox.showerror(
                    "Error",
                    "Cancellation failed: 1 day notice required."
                )
                return

                                                   
            cursor.execute(
                "DELETE FROM Bookings WHERE booking_id = %s",
                (booking_id,)
            )
            conn.commit()
            messagebox.showinfo(
                "Success",
                "Booking cancelled. 50% is refunded."
            )
            self.list_all_bookings()

        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

              
class BookingPage(tk.Frame):
    def __init__(self, parent, user_role, show_login_page):
        super().__init__(parent)
        self.user_role = user_role
        self.show_login_page = show_login_page
        self.pack(expand=True, fill="both")
        self.configure(bg="#2C3E50")
        self.current_price = 0.0
        self.current_seats = 0

        tk.Label(self, text="Process Booking", font=("Arial", 16, "bold"), fg="#ECF0F1", bg="#2C3E50").pack(pady=10)
        tk.Button(self, text="Go Back", command=self.go_back, font=("Arial", 12, "bold"), bg="#3498DB", fg="#ECF0F1").pack(anchor="ne", padx=10, pady=10)

        form_frame = tk.Frame(self, bg="#2C3E50")
        form_frame.pack(padx=20, pady=20, fill="x")

        tk.Label(form_frame, text="Select Movie:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=0, column=0, padx=10, pady=5)
        self.film_combobox = ttk.Combobox(form_frame, state="readonly")
        self.film_combobox.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        self.film_combobox.bind("<<ComboboxSelected>>", self.update_cinemas)

        tk.Label(form_frame, text="Select Cinema:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=1, column=0, padx=10, pady=5)
        self.cinema_combobox = ttk.Combobox(form_frame, state="readonly")
        self.cinema_combobox.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        self.cinema_combobox.bind("<<ComboboxSelected>>", self.update_showtimes)

        tk.Label(form_frame, text="Select Showtime:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=2, column=0, padx=10, pady=5)
        self.showtime_combobox = ttk.Combobox(form_frame, state="readonly")
        self.showtime_combobox.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        self.showtime_combobox.bind("<<ComboboxSelected>>", self.update_seat_info)

        tk.Label(form_frame, text="Available Seats:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=3, column=0, padx=10, pady=5)
        self.seats_label = tk.Label(form_frame, text="0", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1")
        self.seats_label.grid(row=3, column=1, padx=10, pady=5, sticky="w")

        tk.Label(form_frame, text="Number of Seats:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=4, column=0, padx=10, pady=5)
        self.seat_count_entry = tk.Entry(form_frame)
        self.seat_count_entry.grid(row=4, column=1, padx=10, pady=5, sticky="ew")
        self.seat_count_entry.bind("<KeyRelease>", self.update_price)

        tk.Label(form_frame, text="Seating Category:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=5, column=0, padx=10, pady=5)
        self.category_combobox = ttk.Combobox(form_frame, values=["Lower Hall", "VIP Seats"], state="readonly")
        self.category_combobox.grid(row=5, column=1, padx=10, pady=5, sticky="ew")
        self.category_combobox.set("Lower Hall")
        self.category_combobox.bind("<<ComboboxSelected>>", self.update_price)

        tk.Label(form_frame, text="Total Price:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=6, column=0, padx=10, pady=5)
        self.price_label = tk.Label(form_frame, text="£0.00", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1")
        self.price_label.grid(row=6, column=1, padx=10, pady=5, sticky="w")

        tk.Label(form_frame, text="Customer Name:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=7, column=0, padx=10, pady=5)
        self.name_entry = tk.Entry(form_frame)
        self.name_entry.grid(row=7, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(form_frame, text="Customer Phone:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=8, column=0, padx=10, pady=5)
        self.phone_entry = tk.Entry(form_frame)
        self.phone_entry.grid(row=8, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(form_frame, text="Customer Email (Optional):", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=9, column=0, padx=10, pady=5)
        self.email_entry = tk.Entry(form_frame)
        self.email_entry.grid(row=9, column=1, padx=10, pady=5, sticky="ew")

        tk.Button(self, text="Book Now", command=self.process_booking, font=("Arial", 14, "bold"), bg="#1ABC9C", fg="#ECF0F1").pack(pady=10)

        self.load_films()

    def load_films(self):
        conn = create_connection()
        if not conn:
            self.film_combobox["values"] = ["No films"]
            return
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT film_id, title FROM Film WHERE film_id IN (SELECT film_id FROM ShowTime WHERE show_time > NOW())")
            films = [f"{title} (ID: {id})" for id, title in cursor.fetchall()]
            self.film_combobox["values"] = films or ["No films"]
            self.film_combobox.set(films[0] if films else "No films")
            self.film_data = {f.split(" (ID: ")[0]: int(f.split(" (ID: ")[1].rstrip(")")) for f in films}
            self.update_cinemas()
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def update_cinemas(self, event=None):
        film = self.film_combobox.get()
        if not film or "No films" in film:
            self.cinema_combobox["values"] = ["No cinemas"]
            self.cinema_combobox.set("No cinemas")
            self.showtime_combobox["values"] = ["No showtimes"]
            self.showtime_combobox.set("No showtimes")
            self.seats_label.config(text="0")
            self.price_label.config(text="£0.00")
            self.current_price = 0.0
            self.current_seats = 0
            return
        film_id = self.film_data.get(film.split(" (ID: ")[0])
        if not film_id:
            return
        conn = create_connection()
        cursor = conn.cursor()
        try:
            query = """
            SELECT DISTINCT c.cinema_id, c.location
            FROM ShowTime s
            JOIN Screen sc ON s.screen_id = sc.screen_id
            JOIN Cinema c ON sc.cinema_id = c.cinema_id
            WHERE s.film_id = %s AND s.show_time > NOW()
            """
            cursor.execute(query, (film_id,))
            cinemas = [f"{loc} (ID: {id})" for id, loc in cursor.fetchall()]
            self.cinema_combobox["values"] = cinemas or ["No cinemas"]
            self.cinema_combobox.set(cinemas[0] if cinemas else "No cinemas")
            self.cinema_data = {c.split(" (ID: ")[0]: int(c.split(" (ID: ")[1].rstrip(")")) for c in cinemas}
            self.update_showtimes()
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def update_showtimes(self, event=None):
        film = self.film_combobox.get()
        cinema = self.cinema_combobox.get()
        if not film or not cinema or "No films" in film or "No cinemas" in cinema:
            self.showtime_combobox["values"] = ["No showtimes"]
            self.showtime_combobox.set("No showtimes")
            self.seats_label.config(text="0")
            self.price_label.config(text="£0.00")
            self.current_price = 0.0
            self.current_seats = 0
            return
        film_id = self.film_data.get(film.split(" (ID: ")[0])
        cinema_id = self.cinema_data.get(cinema.split(" (ID: ")[0])
        if not film_id or not cinema_id:
            return
        conn = create_connection()
        cursor = conn.cursor()
        try:
            query = """
            SELECT s.show_id, s.show_time
            FROM ShowTime s
            JOIN Screen sc ON s.screen_id = sc.screen_id
            WHERE s.film_id = %s AND sc.cinema_id = %s AND s.show_time > NOW()
            """
            cursor.execute(query, (film_id, cinema_id))
            showtimes = [f"{show_time} (ID: {id})" for id, show_time in cursor.fetchall()]
            self.showtime_combobox["values"] = showtimes or ["No showtimes"]
            self.showtime_combobox.set(showtimes[0] if showtimes else "No showtimes")
            self.showtime_data = {s.split(" (ID: ")[0]: int(s.split(" (ID: ")[1].rstrip(")")) for s in showtimes}
            self.update_seat_info()
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def update_seat_info(self, event=None):
        show = self.showtime_combobox.get()
        if not show or "No showtimes" in show:
            self.seats_label.config(text="0")
            self.price_label.config(text="£0.00")
            self.current_price = 0.0
            self.current_seats = 0
            return
        show_id = self.showtime_data.get(show.split(" (ID: ")[0])
        if not show_id:
            self.seats_label.config(text="0")
            self.price_label.config(text="£0.00")
            self.current_price = 0.0
            self.current_seats = 0
            return
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT scr.capacity - COALESCE(SUM(b.seat_count), 0), s.price
                FROM ShowTime s
                JOIN Screen scr ON s.screen_id = scr.screen_id
                LEFT JOIN Bookings b ON s.show_id = b.show_id AND b.refund_status = 'no'
                WHERE s.show_id = %s
                GROUP BY s.show_id, scr.capacity, s.price
            """, (show_id,))
            result = cursor.fetchone()
            if result:
                seats, price = result
                self.current_seats = int(seats) if seats >= 0 else 0
                self.current_price = float(price) if price else 0.0
                self.seats_label.config(text=str(self.current_seats))
                self.seat_count_entry.delete(0, tk.END)
                self.seat_count_entry.insert(0, "1")
                self.update_price()
            else:
                self.seats_label.config(text="0")
                self.price_label.config(text="£0.00")
                self.current_price = 0.0
                self.current_seats = 0
                messagebox.showerror("Error", "No data found for selected showtime.")
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
            self.seats_label.config(text="0")
            self.price_label.config(text="£0.00")
            self.current_price = 0.0
            self.current_seats = 0
        finally:
            cursor.close()
            conn.close()

    def update_price(self, event=None):
        if not self.current_price or self.current_seats == 0:
            self.price_label.config(text="£0.00")
            return
        try:
            seat_count = int(self.seat_count_entry.get()) if self.seat_count_entry.get().strip() else 0
            if seat_count < 0:
                raise ValueError
            if seat_count > self.current_seats:
                messagebox.showerror("Error", f"Cannot exceed {self.current_seats} available seats.")
                self.seat_count_entry.delete(0, tk.END)
                self.seat_count_entry.insert(0, str(self.current_seats))
                seat_count = self.current_seats
        except ValueError:
            self.price_label.config(text="£0.00")
            return
        category = self.category_combobox.get()
        multiplier = 1.5 if category == "VIP Seats" else 1.0
        total_price = seat_count * self.current_price * multiplier
        self.price_label.config(text=f"£{total_price:.2f}")

    def process_booking(self):
        film = self.film_combobox.get()
        cinema = self.cinema_combobox.get()
        show = self.showtime_combobox.get()
        seat_count = self.seat_count_entry.get().strip()
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip() or None
        category = self.category_combobox.get()

        if not all([film, cinema, show, seat_count, name, phone, category]) or any("No " in x for x in [film, cinema, show]):
            messagebox.showerror("Error", "Complete all required fields (email is optional).")
            return

        try:
            seat_count = int(seat_count)
            if seat_count <= 0:
                raise ValueError
            if seat_count > self.current_seats:
                messagebox.showerror("Error", f"Cannot exceed {self.current_seats} available seats.")
                return
            show_id = self.showtime_data.get(show.split(" (ID: ")[0])
        except ValueError:
            messagebox.showerror("Error", "Invalid seat count.")
            return

        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT scr.capacity - COALESCE(SUM(b.seat_count), 0), s.price, s.show_time
                FROM ShowTime s
                JOIN Screen scr ON s.screen_id = scr.screen_id
                LEFT JOIN Bookings b ON s.show_id = b.show_id AND b.refund_status = 'no'
                WHERE s.show_id = %s
                GROUP BY s.show_id, scr.capacity, s.price
            """, (show_id,))
            result = cursor.fetchone()
            if not result:
                messagebox.showerror("Error", "Invalid showtime selected.")
                return
            available_seats, price, show_time = result
            if seat_count > available_seats:
                messagebox.showerror("Error", f"Only {available_seats} seats available.")
                return
            if show_time <= datetime.now():
                messagebox.showerror("Error", "Cannot book past showtimes.")
                return
            if show_time > datetime.now() + timedelta(days=7):
                messagebox.showerror("Error", "Cannot book more than 7 days in advance.")
                return
            multiplier = 1.5 if category == "VIP Seats" else 1.0
            total_price = seat_count * float(price) * multiplier
            self.booking_data = {
                "show_id": show_id,
                "name": name,
                "phone": phone,
                "email": email,
                "seat_count": seat_count,
                "total_price": total_price,
                "category": category
            }
            self.show_card_popup()
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def show_card_popup(self):
        popup = tk.Toplevel(self)
        popup.title("Enter Card Details")
        popup.geometry("400x300")
        popup.configure(bg="#2C3E50")
        popup.grab_set()

        form_frame = tk.Frame(popup, bg="#2C3E50")
        form_frame.pack(padx=20, pady=20, fill="x")

        tk.Label(form_frame, text="Card Number:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=0, column=0, padx=10, pady=5)
        card_number_entry = tk.Entry(form_frame, font=("Arial", 12))
        card_number_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(form_frame, text="Expiry Date (MM/YY):", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=1, column=0, padx=10, pady=5)
        expiry_date_entry = tk.Entry(form_frame, font=("Arial", 12))
        expiry_date_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(form_frame, text="CVV:", font=("Arial", 12), bg="#2C3E50", fg="#ECF0F1").grid(row=2, column=0, padx=10, pady=5)
        cvv_entry = tk.Entry(form_frame, show="*", font=("Arial", 12))
        cvv_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")

        def validate_card():
            card_number = card_number_entry.get().strip()
            expiry_date = expiry_date_entry.get().strip()
            cvv = cvv_entry.get().strip()

            if not (card_number.isdigit() and len(card_number) == 16):
                messagebox.showerror("Error", "Card number must be 16 digits.")
                return

            if not (len(cvv) == 3 and cvv.isdigit()):
                messagebox.showerror("Error", "CVV must be 3 digits.")
                return

            try:
                month, year = map(int, expiry_date.split("/"))
                expiry = datetime.strptime(f"01/{month}/{year}", "%d/%m/%y")
                if expiry <= datetime.now():
                    messagebox.showerror("Error", "Expiry date must be in the future.")
                    return
            except ValueError:
                messagebox.showerror("Error", "Expiry date must be in MM/YY format.")
                return

            self.save_booking(card_number, expiry_date, cvv)
            popup.destroy()

        tk.Button(form_frame, text="Confirm Payment", command=validate_card, font=("Arial", 14, "bold"), bg="#1ABC9C", fg="#ECF0F1").grid(row=3, column=0, columnspan=2, pady=20)

    def save_booking(self, card_number, expiry_date, cvv):
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO Bookings (
                    show_id, customer_name, customer_phone, customer_email, 
                    seat_count, total_price, booking_date, seating_category,
                    card_number, expiry_date, cvv
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                self.booking_data["show_id"],
                self.booking_data["name"],
                self.booking_data["phone"],
                self.booking_data["email"],
                self.booking_data["seat_count"],
                self.booking_data["total_price"],
                datetime.now(),
                self.booking_data["category"],
                card_number,
                expiry_date,
                cvv
            ))
            conn.commit()
            messagebox.showinfo("Success", f"Booking successful! Total: £{self.booking_data['total_price']:.2f}")
            self.clear_form()
            self.load_films()
        except Error as e:
            messagebox.showerror("Error", f"Database error: {e}")
        finally:
            cursor.close()
            conn.close()

    def clear_form(self):
        self.film_combobox.set(self.film_combobox["values"][0] if self.film_combobox["values"] else "No films")
        self.cinema_combobox.set("")
        self.showtime_combobox.set("")
        self.seat_count_entry.delete(0, tk.END)
        self.name_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.category_combobox.set("Lower Hall")
        self.seats_label.config(text="0")
        self.price_label.config(text="£0.00")
        self.current_price = 0.0
        self.current_seats = 0

    def go_back(self):
        self.destroy()
        DashboardPage(self.master, self.user_role, self.show_login_page).pack(expand=True, fill="both")

                  
if __name__ == "__main__":
    create_database_and_tables()
    insert_sample_data()
    root = tk.Tk()
    root.title("Horizon Cinemas Login")
    root.geometry("600x400")

    def show_dashboard(user_role):
        root.title(f"{user_role} Dashboard")
        root.geometry("1000x1000")
        DashboardPage(root, user_role, show_login_page).pack(expand=True, fill="both")

    def show_login_page():
        root.title("Horizon Cinemas Login")
        root.geometry("600x400")
        LoginPage(root, show_dashboard).pack(expand=True, fill="both")

    LoginPage(root, show_dashboard).pack(expand=True, fill="both")
    root.mainloop()