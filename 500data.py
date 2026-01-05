import mysql.connector
from faker import Faker
import random
from datetime import datetime, timedelta

# Inisialisasi Faker dengan seed NIM kalian
fake = Faker('id_ID')
Faker.seed(103072400049)

# === KONEKSI KE MYSQL ===
conn = mysql.connector.connect(
    host='localhost',
    user='root',          # GANTI jika pakai user lain (misal: 'yohanna')
    password='',          # GANTI jika MySQL-mu ada password
    database='manajemen_sepakbola'
)
cursor = conn.cursor()

TARGET = 500000
BATCH_SIZE = 10000  # Insert per 10.000 baris

def batch_insert(query, data):
    for i in range(0, len(data), BATCH_SIZE):
        batch = data[i:i + BATCH_SIZE]
        cursor.executemany(query, batch)
        conn.commit()
        print(f"  → {min(i + BATCH_SIZE, len(data))} baris diproses...")

print("🚀 Mulai generate 500.000 data untuk semua tabel...\n")

# === 1. CLUB ===
print("1. Generating Club...")
clubs = []
for i in range(1, TARGET + 1):
    clubs.append((
        i,
        fake.company() + " FC",
        fake.city(),
        random.randint(1901, 2025)  # ✅ Diperbaiki: 1901 (bukan 1900)
    ))
batch_insert(
    "INSERT INTO Club (club_id, nama_club, kota_asal, tahun_berdiri) VALUES (%s, %s, %s, %s)",
    clubs
)
print("✅ Club: 500.000 baris\n")

# === 2. PEMAIN ===
print("2. Generating Pemain...")
pemain = []
for i in range(1, TARGET + 1):
    pemain.append((
        i,
        random.randint(1, TARGET),
        fake.name(),
        random.choice(['GK', 'DEF', 'MID', 'FWD']),
        random.randint(1, 99)
    ))
batch_insert(
    "INSERT INTO Pemain (pemain_id, club_id, nama_pemain, posisi, nomor_punggung) VALUES (%s, %s, %s, %s, %s)",
    pemain
)
print("✅ Pemain: 500.000 baris\n")

# === 3. PERTANDINGAN ===
print("3. Generating Pertandingan...")
pertandingan = []
start_date = datetime(2020, 1, 1)
for i in range(1, TARGET + 1):
    days = random.randint(0, 5 * 365)
    tanggal = start_date + timedelta(days=days)
    home = random.randint(1, TARGET)
    away = random.randint(1, TARGET)
    while home == away:
        away = random.randint(1, TARGET)
    pertandingan.append((
        i,
        tanggal.strftime('%Y-%m-%d'),
        home,
        away,
        random.randint(0, 10),
        random.randint(0, 10)
    ))
batch_insert(
    "INSERT INTO Pertandingan (pertandingan_id, tanggal_pertandingan, club_home, club_away, skor_home, skor_away) VALUES (%s, %s, %s, %s, %s, %s)",
    pertandingan
)
print("✅ Pertandingan: 500.000 baris\n")

# === 4. GOAL ===
print("4. Generating Goal...")
goal = []
for i in range(1, TARGET + 1):
    goal.append((
        i,
        random.randint(1, TARGET),
        random.randint(1, TARGET),
        random.randint(1, 120)
    ))
batch_insert(
    "INSERT INTO Goal (goal_id, pertandingan_id, pemain_id, menit_ke) VALUES (%s, %s, %s, %s)",
    goal
)
print("✅ Goal: 500.000 baris\n")

# === 5. PENONTON ===
print("5. Generating Penonton...")
penonton = []
for i in range(1, TARGET + 1):
    penonton.append((
        i,
        random.randint(1, TARGET),
        fake.name(),
        fake.city()
    ))
batch_insert(
    "INSERT INTO Penonton (penonton_id, pertandingan_id, nama_penonton, kota_asal) VALUES (%s, %s, %s, %s)",
    penonton
)
print("✅ Penonton: 500.000 baris\n")

# === VERIFIKASI ===
print("🔍 Verifikasi total data:")
for table in ['Club', 'Pemain', 'Pertandingan', 'Goal', 'Penonton']:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"📊 {table}: {count} baris")

# Tutup koneksi
cursor.close()
conn.close()
print("\n🎉 SEMUA DATA BERHASIL DIGENERATE DENGAN AMAN!")