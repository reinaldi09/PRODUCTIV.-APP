from datetime import datetime
from app.database.db import SessionLocal, engine, Base
from app.database.db_content import ProfileUser, TaskUser, Feedback

def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables ready.")


def input_manual_feedback():
    db = SessionLocal()

    try:
        print("📝 Tambah feedback secara manual\n")

        # Ambil input user
        feedback_ai = input("Masukkan feedback task: ").strip()

        # # Cari profile yang aktif (misal: Reinaldi)
        # feedback = db.query(Feedback).first()
        profile = db.query(ProfileUser).filter_by(name="Reinaldi").first()
        if not profile:
            print("⚠️ Profil 'Reinaldi' tidak ditemukan. Buat dulu di seed_data()!")
            return

        # Simpan ke database
        new_feedback = Feedback(
            profile_id=profile.id,
            feedback=feedback_ai
            )

        db.add(new_feedback)
        db.commit()
        print(f"✅ feedback '{feedback_ai}' berhasil disimpan untuk {profile.name}.")

    except Exception as e:
        db.rollback()
        print("❌ Gagal menyimpan task:", e)
    finally:
        db.close()


def main():
    init_db()
    input_manual_feedback()


if __name__ == "__main__":
    main()
