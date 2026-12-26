"""Учебная касса. Расчёты в целых рублях без платёжных операций."""
import sqlite3


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE IF NOT EXISTS shows(
                id INTEGER PRIMARY KEY, film TEXT NOT NULL, start TEXT NOT NULL,
                price INTEGER NOT NULL CHECK(price>0));
            CREATE TABLE IF NOT EXISTS tickets(
                show_id INTEGER REFERENCES shows(id), seat INTEGER CHECK(seat BETWEEN 1 AND 32),
                sold TEXT DEFAULT (datetime('now','localtime')), PRIMARY KEY(show_id,seat));
        """)
        with self.db:
            self.db.executemany('INSERT OR IGNORE INTO shows VALUES(?,?,?,?)', [
                (1, 'Северный ветер', '12:30', 250), (2, 'За горизонтом', '16:00', 350),
                (3, 'Огни города', '19:20', 420)])

    def sessions(self):
        return self.db.execute('SELECT * FROM shows ORDER BY start').fetchall()

    def occupied(self, show):
        return {r[0] for r in self.db.execute('SELECT seat FROM tickets WHERE show_id=?',(show,))}

    def sale(self, show, seats):
        seats = list(seats)
        if not seats or any(type(n) is not int or not 1 <= n <= 32 for n in seats):
            raise ValueError('Выберите места с 1 по 32.')
        try:
            with self.db:
                self.db.executemany('INSERT INTO tickets(show_id,seat) VALUES(?,?)',
                                    [(show, n) for n in seats])
                price = self.db.execute('SELECT price FROM shows WHERE id=?',(show,)).fetchone()[0]
                return price * len(seats)
        except sqlite3.IntegrityError as exc:
            raise ValueError('Сеанс не найден или место занято. Продажа отменена.') from exc

    def refund(self, show, seat):
        with self.db:
            if self.db.execute('DELETE FROM tickets WHERE show_id=? AND seat=?',
                               (show, seat)).rowcount == 0:
                raise ValueError('Проданный билет не найден.')
