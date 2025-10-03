import os
import sqlite3
from typing import Iterable, Tuple, Optional


DB_PATH = os.path.join("instance", "app.db")


def get_connection() -> sqlite3.Connection:
	conn = sqlite3.connect(DB_PATH)
	conn.row_factory = sqlite3.Row
	return conn


def init_db() -> None:
	os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
	conn = get_connection()
	cur = conn.cursor()
	cur.executescript(
		"""
		CREATE TABLE IF NOT EXISTS events (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			name TEXT NOT NULL,
			date TEXT,
			organizer TEXT
		);

		CREATE TABLE IF NOT EXISTS participants (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			event_id INTEGER NOT NULL,
			name TEXT NOT NULL,
			email TEXT,
			phone TEXT,
			FOREIGN KEY(event_id) REFERENCES events(id)
		);

		CREATE TABLE IF NOT EXISTS certificates (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			participant_id INTEGER NOT NULL,
			token TEXT UNIQUE NOT NULL,
			file_path TEXT,
			created_at TEXT DEFAULT (datetime('now')),
			FOREIGN KEY(participant_id) REFERENCES participants(id)
		);

		CREATE TABLE IF NOT EXISTS deliveries (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			certificate_id INTEGER NOT NULL,
			channel TEXT CHECK(channel IN ('email','whatsapp')),
			status TEXT CHECK(status IN ('pending','delivered','bounced')) DEFAULT 'pending',
			last_update TEXT DEFAULT (datetime('now')),
			FOREIGN KEY(certificate_id) REFERENCES certificates(id)
		);
		"""
	)
	conn.commit()
	conn.close()


def insert_event(name: str, date: str, organizer: str) -> int:
	conn = get_connection()
	cur = conn.cursor()
	cur.execute("INSERT INTO events (name, date, organizer) VALUES (?,?,?)", (name, date, organizer))
	conn.commit()
	event_id = cur.lastrowid
	conn.close()
	return event_id


def insert_participant(event_id: int, name: str, email: Optional[str], phone: Optional[str]) -> int:
	conn = get_connection()
	cur = conn.cursor()
	cur.execute(
		"INSERT INTO participants (event_id, name, email, phone) VALUES (?,?,?,?)",
		(event_id, name, email, phone),
	)
	conn.commit()
	participant_id = cur.lastrowid
	conn.close()
	return participant_id


def insert_certificate(participant_id: int, token: str, file_path: str) -> int:
	conn = get_connection()
	cur = conn.cursor()
	cur.execute(
		"INSERT INTO certificates (participant_id, token, file_path) VALUES (?,?,?)",
		(participant_id, token, file_path),
	)
	conn.commit()
	certificate_id = cur.lastrowid
	conn.close()
	return certificate_id


def list_certificates_by_event(event_id: int) -> Iterable[sqlite3.Row]:
	conn = get_connection()
	cur = conn.cursor()
	cur.execute(
		"""
		SELECT c.id as certificate_id, c.token, c.file_path, p.name, p.email, p.phone
		FROM certificates c
		JOIN participants p ON p.id = c.participant_id
		WHERE p.event_id = ?
		ORDER BY c.id DESC
		""",
		(event_id,),
	)
	rows = cur.fetchall()
	conn.close()
	return rows


def get_certificate_by_token(token: str) -> Optional[sqlite3.Row]:
	conn = get_connection()
	cur = conn.cursor()
	cur.execute(
		"""
		SELECT c.id as certificate_id, c.file_path, p.name, p.email, p.phone, e.name as event_name, e.date, e.organizer
		FROM certificates c
		JOIN participants p ON p.id = c.participant_id
		JOIN events e ON e.id = p.event_id
		WHERE c.token = ?
		""",
		(token,),
	)
	row = cur.fetchone()
	conn.close()
	return row

