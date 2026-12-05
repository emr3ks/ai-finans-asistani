import sqlite3
from pathlib import Path
from typing import Dict, Iterable, List, Optional


DB_DIZINI = Path(__file__).resolve().parent
DB_YOLU = DB_DIZINI / "finans_verileri.db"


def get_connection() -> sqlite3.Connection:
    DB_DIZINI.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_YOLU)
    conn.row_factory = sqlite3.Row
    return conn


def tablo_olustur() -> None:
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kart_borclari (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                banka_adi TEXT,
                kart_adi TEXT,
                donem_borcu REAL DEFAULT 0,
                kalan_borc REAL DEFAULT 0,
                gecmis_borc REAL DEFAULT 0,
                asgari_odeme REAL DEFAULT 0,
                son_odeme_tarihi TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS islemler (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                banka_adi TEXT,
                tarih TEXT,
                aciklama TEXT,
                tutar REAL DEFAULT 0,
                kategori TEXT,
                taksit_durumu TEXT
            )
        """)


def _sayi(deger, varsayilan: float = 0.0) -> float:
    try:
        return float(str(deger).replace(".", "").replace(",", "."))
    except (TypeError, ValueError):
        return varsayilan


def kart_borc_ekle(kayit: Dict) -> int:
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO kart_borclari
            (banka_adi, kart_adi, donem_borcu, kalan_borc, gecmis_borc,
             asgari_odeme, son_odeme_tarihi)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            kayit.get("banka_adi", ""), kayit.get("kart_adi", ""),
            _sayi(kayit.get("donem_borcu")), _sayi(kayit.get("kalan_borc")),
            _sayi(kayit.get("gecmis_borc")), _sayi(kayit.get("asgari_odeme")),
            kayit.get("son_odeme_tarihi", ""),
        ))
        return cur.lastrowid


def kart_borc_listele() -> List[Dict]:
    with get_connection() as conn:
        satirlar = conn.execute("SELECT * FROM kart_borclari ORDER BY id DESC").fetchall()
    return [dict(s) for s in satirlar]


def islem_ekle(kayit: Dict) -> int:
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO islemler
            (banka_adi, tarih, aciklama, tutar, kategori, taksit_durumu)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            kayit.get("banka_adi", ""), kayit.get("tarih", ""),
            kayit.get("aciklama", ""), _sayi(kayit.get("tutar")),
            kayit.get("kategori", "Genel"), kayit.get("taksit_durumu", ""),
        ))
        return cur.lastrowid


def islem_listele() -> List[Dict]:
    with get_connection() as conn:
        satirlar = conn.execute("SELECT * FROM islemler ORDER BY id DESC").fetchall()
    return [dict(s) for s in satirlar]


def kart_borc_sil(kayit_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM kart_borclari WHERE id = ?", (kayit_id,))


def islem_sil(kayit_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM islemler WHERE id = ?", (kayit_id,))


def tum_kayitlari_sil() -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM kart_borclari")
        conn.execute("DELETE FROM islemler")


tablo_olustur()
