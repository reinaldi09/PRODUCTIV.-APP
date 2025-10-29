from datetime import datetime
from db import SessionLocal, engine, Base
from db_content import ProfileUser, TaskUser  # pastikan import dari model yang benar

def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables ready.")


def input_manual_task():
    db = SessionLocal()

    try:
        print("📝 Tambah task baru secara manual\n")

        # Ambil input user
        task_name = input("Masukkan nama task: ").strip()
        due_date_str = input("Masukkan due date (format: YYYY-MM-DD): ").strip()
        reason = input("Masukkan alasan atau tujuan task ini: ").strip()

        # Konversi due date
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            except ValueError:
                print("⚠️ Format tanggal salah! Gunakan format YYYY-MM-DD.")
                return

        # Cari profile yang aktif (misal: Reinaldi)
        profile = db.query(ProfileUser).filter_by(name="Reinaldi").first()
        if not profile:
            print("⚠️ Profil 'Reinaldi' tidak ditemukan. Buat dulu di seed_data()!")
            return

        # Simpan ke database
        new_task = TaskUser(
            profile_id=profile.id,
            task_name=task_name,
            reason=reason,
            target=due_date
        )

        db.add(new_task)
        db.commit()
        print(f"✅ Task '{task_name}' berhasil disimpan untuk {profile.name}.")

    except Exception as e:
        db.rollback()
        print("❌ Gagal menyimpan task:", e)
    finally:
        db.close()


def main():
    init_db()
    input_manual_task()


if __name__ == "__main__":
    main()
