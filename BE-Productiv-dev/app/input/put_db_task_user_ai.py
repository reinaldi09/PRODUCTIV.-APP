import sys
import json
import time
from datetime import datetime
from app.database.db import SessionLocal, engine, Base
from app.database.db_content import TaskUser, ProfileUser
# from app.generate.generated_AI import generate_task  # Commented out - using Llama
from app.generate.generated_AI_Llama import generate_task

# 1️⃣ Inisialisasi Database
def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables ready.")


# 2️⃣ Simpan hasil AI ke database
def save_ai_result_to_db(ai_output: str):
    db = SessionLocal()

    try:
        # Bersihkan output AI agar bisa diparse ke JSON
        clean_output = ai_output.strip().replace("```json", "").replace("```", "")
        data = json.loads(clean_output)

        # Ambil profil pengguna (sementara statis)
        profile = db.query(ProfileUser).filter_by(name="Reinaldi").first()
        if not profile:
            print("⚠️ Profil 'Reinaldi' tidak ditemukan. Jalankan fungsi seed_data() terlebih dahulu.")
            return

        for task in data.get("generated_task", []):
            task_name = task.get("task_name")
            due_date_str = task.get("due_date")
            reasoning = task.get("reasoning")

            # Convert due_date ke tipe datetime.date
            due_date = None
            if due_date_str:
                try:
                    due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
                except Exception:
                    print(f"⚠️ Tidak bisa parse tanggal: {due_date_str}")

            # Cek apakah task sudah ada
            existing_task = db.query(TaskUser).filter_by(task_name=task_name, profile_id=profile.id).first()

            if not existing_task:
                # Buat task baru
                new_task = TaskUser(
                    profile_id=profile.id,
                    task_name=task_name,
                    reason=reasoning[:200] if reasoning else None,
                    target=due_date,
                )
                db.add(new_task)
                db.commit()
                db.refresh(new_task)
                print(f"🆕 Task baru dibuat: {task_name}")
            else:
                print(f"ℹ️ Task '{task_name}' sudah ada, dilewati.")

    except json.JSONDecodeError as e:
        print("❌ Gagal parsing output AI ke JSON:", e)
        print(ai_output)
    except Exception as e:
        db.rollback()
        print("❌ Error saat simpan ke DB:", e)
    finally:
        db.close()


# 3️⃣ Main Program
def main():
    model = generate_task()

    if len(sys.argv) < 2:
        print("Gunakan: python main.py 'deskripsi tugas kamu'")
        return

    user_input = " ".join(sys.argv[1:])

    # ⏱️ Mulai timer
    start_time = time.time()

    # Jalankan AI
    response = model.generate_content(user_input)
    ai_output = response.text

    # ⏱️ Akhiri timer
    end_time = time.time()
    elapsed_time = end_time - start_time

    print("\n--- Jawaban AI ---")
    print(ai_output)
    print(f"\n⏱️ Waktu eksekusi: {elapsed_time:.2f} detik")

    # Simpan hasilnya ke DB
    save_ai_result_to_db(ai_output)

    print("\n✅ Proses selesai. Data tersimpan ke tabel 'task_user'.")


if __name__ == "__main__":
    main()
