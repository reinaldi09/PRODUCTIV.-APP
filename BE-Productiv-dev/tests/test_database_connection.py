from sqlalchemy import create_engine

engine = create_engine("postgresql://admin:admin123@localhost:2341/productivity_database")

try:
    with engine.connect() as conn:
        print("✅ Koneksi berhasil!")
except Exception as e:
    print("❌ Gagal konek:", e)
