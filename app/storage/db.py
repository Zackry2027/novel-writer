import sqlite3
import json
from typing import Optional
from app.config import DB_PATH


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL DEFAULT '未命名作品',
            author TEXT NOT NULL DEFAULT '佚名',
            genre TEXT NOT NULL DEFAULT '玄幻',
            style TEXT NOT NULL DEFAULT '正剧',
            outline TEXT DEFAULT '',
            plot_summary TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS chapters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            chapter_number INTEGER NOT NULL,
            title TEXT NOT NULL DEFAULT '未命名章节',
            outline TEXT DEFAULT '',
            content TEXT DEFAULT '',
            summary TEXT DEFAULT '',
            word_count INTEGER DEFAULT 0,
            status TEXT DEFAULT '大纲',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS characters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            traits TEXT DEFAULT '',
            backstory TEXT DEFAULT '',
            relationships TEXT DEFAULT '',
            arc TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT DEFAULT '',
            significance TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS lore (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT DEFAULT '',
            category TEXT DEFAULT '设定',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );
    """)
    conn.commit()
    conn.close()


def row_to_dict(row):
    if row is None:
        return None
    return dict(row)


def rows_to_list(rows):
    return [dict(r) for r in rows]


# ─── Projects ─────────────────────────────────────────────────

def get_all_projects():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM projects ORDER BY updated_at DESC").fetchall()
    conn.close()
    return rows_to_list(rows)


def get_project(project_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


def create_project(title: str, author: str, genre: str, style: str):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO projects (title, author, genre, style) VALUES (?, ?, ?, ?)",
        (title, author, genre, style),
    )
    project_id = cur.lastrowid
    conn.commit()
    conn.close()
    return get_project(project_id)


def update_project(project_id: int, **kwargs):
    allowed = {"title", "author", "genre", "style", "outline", "plot_summary"}
    updates = {k: v for k, v in kwargs.items() if k in allowed}
    if not updates:
        return get_project(project_id)
    sets = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [project_id]
    conn = get_connection()
    conn.execute(f"UPDATE projects SET {sets}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()
    conn.close()
    return get_project(project_id)


def delete_project(project_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    conn.commit()
    conn.close()


# ─── Chapters ─────────────────────────────────────────────────

def get_chapters(project_id: int):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM chapters WHERE project_id = ? ORDER BY chapter_number",
        (project_id,),
    ).fetchall()
    conn.close()
    return rows_to_list(rows)


def get_chapter(chapter_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM chapters WHERE id = ?", (chapter_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


def create_chapter(project_id: int, title: str, chapter_number: Optional[int] = None):
    conn = get_connection()
    if chapter_number is None:
        max_num = conn.execute(
            "SELECT COALESCE(MAX(chapter_number), 0) FROM chapters WHERE project_id = ?",
            (project_id,),
        ).fetchone()[0]
        chapter_number = max_num + 1
    cur = conn.execute(
        "INSERT INTO chapters (project_id, chapter_number, title) VALUES (?, ?, ?)",
        (project_id, chapter_number, title),
    )
    chapter_id = cur.lastrowid
    conn.commit()
    conn.close()
    return get_chapter(chapter_id)


def update_chapter(chapter_id: int, **kwargs):
    allowed = {"title", "outline", "content", "summary", "word_count", "status", "chapter_number"}
    updates = {k: v for k, v in kwargs.items() if k in allowed}
    if not updates:
        return get_chapter(chapter_id)
    sets = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [chapter_id]
    conn = get_connection()
    conn.execute(f"UPDATE chapters SET {sets}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()
    conn.close()
    return get_chapter(chapter_id)


def delete_chapter(chapter_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM chapters WHERE id = ?", (chapter_id,))
    conn.commit()
    conn.close()


def bulk_create_chapters(project_id: int, titles: list[str]):
    conn = get_connection()
    max_num = conn.execute(
        "SELECT COALESCE(MAX(chapter_number), 0) FROM chapters WHERE project_id = ?",
        (project_id,),
    ).fetchone()[0]
    rows = [(project_id, max_num + 1 + i, t) for i, t in enumerate(titles)]
    conn.executemany(
        "INSERT INTO chapters (project_id, chapter_number, title) VALUES (?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()

def reorder_chapters(project_id: int, chapter_ids: list[int]):
    conn = get_connection()
    for i, cid in enumerate(chapter_ids):
        conn.execute(
            "UPDATE chapters SET chapter_number = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND project_id = ?",
            (i + 1, cid, project_id),
        )
    conn.commit()
    conn.close()


# ─── Characters ───────────────────────────────────────────────

def get_characters(project_id: int):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM characters WHERE project_id = ? ORDER BY name", (project_id,)
    ).fetchall()
    conn.close()
    return rows_to_list(rows)


def create_character(project_id: int, name: str, traits: str = "", backstory: str = "",
                     relationships: str = "", arc: str = ""):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO characters (project_id, name, traits, backstory, relationships, arc) VALUES (?, ?, ?, ?, ?, ?)",
        (project_id, name, traits, backstory, relationships, arc),
    )
    char_id = cur.lastrowid
    conn.commit()
    conn.close()
    return get_character(char_id)


def get_character(char_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM characters WHERE id = ?", (char_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


def update_character(char_id: int, **kwargs):
    allowed = {"name", "traits", "backstory", "relationships", "arc"}
    updates = {k: v for k, v in kwargs.items() if k in allowed}
    if not updates:
        return get_character(char_id)
    sets = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [char_id]
    conn = get_connection()
    conn.execute(f"UPDATE characters SET {sets}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()
    conn.close()
    return get_character(char_id)


def delete_character(char_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM characters WHERE id = ?", (char_id,))
    conn.commit()
    conn.close()


# ─── Locations ────────────────────────────────────────────────

def get_locations(project_id: int):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM locations WHERE project_id = ? ORDER BY name", (project_id,)
    ).fetchall()
    conn.close()
    return rows_to_list(rows)


def create_location(project_id: int, name: str, description: str = "", significance: str = ""):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO locations (project_id, name, description, significance) VALUES (?, ?, ?, ?)",
        (project_id, name, description, significance),
    )
    loc_id = cur.lastrowid
    conn.commit()
    conn.close()
    return get_location(loc_id)


def get_location(loc_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM locations WHERE id = ?", (loc_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


def update_location(loc_id: int, **kwargs):
    allowed = {"name", "description", "significance"}
    updates = {k: v for k, v in kwargs.items() if k in allowed}
    if not updates:
        return get_location(loc_id)
    sets = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [loc_id]
    conn = get_connection()
    conn.execute(f"UPDATE locations SET {sets}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()
    conn.close()
    return get_location(loc_id)


def delete_location(loc_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM locations WHERE id = ?", (loc_id,))
    conn.commit()
    conn.close()


# ─── Lore ──────────────────────────────────────────────────────

def get_lore_entries(project_id: int):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM lore WHERE project_id = ? ORDER BY category, title", (project_id,)
    ).fetchall()
    conn.close()
    return rows_to_list(rows)


def create_lore(project_id: int, title: str, content: str = "", category: str = "设定"):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO lore (project_id, title, content, category) VALUES (?, ?, ?, ?)",
        (project_id, title, content, category),
    )
    lore_id = cur.lastrowid
    conn.commit()
    conn.close()
    return get_lore_entry(lore_id)


def get_lore_entry(lore_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM lore WHERE id = ?", (lore_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


def update_lore(lore_id: int, **kwargs):
    allowed = {"title", "content", "category"}
    updates = {k: v for k, v in kwargs.items() if k in allowed}
    if not updates:
        return get_lore_entry(lore_id)
    sets = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [lore_id]
    conn = get_connection()
    conn.execute(f"UPDATE lore SET {sets}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
    conn.commit()
    conn.close()
    return get_lore_entry(lore_id)


def delete_lore(lore_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM lore WHERE id = ?", (lore_id,))
    conn.commit()
    conn.close()
