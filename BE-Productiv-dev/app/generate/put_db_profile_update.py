# Generate profile updates using AI and store in database
import sys
import json
from datetime import datetime
from app.database.db import SessionLocal, engine, Base
from app.database.model import ProfileUser, TaskUser, TaskProfileUpdate
# from app.generate.generated_AI import generate_profile_update  # Commented out - using Llama
from app.generate.generated_AI_Llama import generate_profile_update
import time


# =========================================================
# 1️⃣ Inisialisasi Database
# =========================================================
def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables ready.")


# =========================================================
# 2️⃣ Ambil data profil user (untuk konteks AI)
# =========================================================
def get_user_profile(db, supabase_user_id=None):
    if supabase_user_id:
        profile = db.query(ProfileUser).filter_by(supabase_user_id=supabase_user_id).first()
    else:
        profile = db.query(ProfileUser).first()

    if not profile:
        print(f"Belum ada data profil user di DB untuk user_id: {supabase_user_id}")
        return None

    return {
        "name": profile.name,
        "pekerjaan": profile.pekerjaan,
        "status": profile.status,
        "waktu_luang_harian": profile.waktu_luang_harian,
        "goals_utama": profile.goals_utama,
    }


# =========================================================
# 3️⃣ Ambil top 5 task dengan skor tertinggi (untuk konteks AI)
# =========================================================
def get_top_tasks(db, supabase_user_id=None):
    """Ambil 5 task dengan skor tertinggi untuk konteks AI"""
    query = db.query(TaskUser).order_by(TaskUser.score.desc())
    if supabase_user_id:
        query = query.filter_by(profile_id=supabase_user_id)

    # Only include tasks that are not done
    query = query.filter(TaskUser.status != True)

    top_scores = query.limit(5).all()

    result = []
    for s in top_scores:
        result.append({
            "task_name": s.task_name,
            "score": float(s.score),
            "ai_reasoning": s.ai_reasoning,
            "status": s.status
        })
    return result


# =========================================================
# 4️⃣ Simpan hasil AI ke database
# =========================================================
def save_profile_update_to_db(db, ai_output: str, supabase_user_id=None):
    try:
        clean_output = ai_output.strip().replace("```json", "").replace("```", "")
        data = json.loads(clean_output)

        # Check if profile update already exists for this user
        existing_update = db.query(TaskProfileUpdate).filter_by(profile_id=supabase_user_id).first()

        if existing_update:
            # Update existing entry
            existing_update.status = data.get("Status", "normal")
            existing_update.recommended_priority_slots = data.get("recommended_priority_slots", 3)
            existing_update.motivational_quote = data.get("motivational_quote", "Keep pushing forward!")

            # Handle nested mental_health_tip structure
            mental_health = data.get("mental_health_tip", {})
            existing_update.mental_problem = mental_health.get("problem", "No specific issues detected")
            existing_update.mental_solution = mental_health.get("solution", "Continue with current habits")

            existing_update.updated_at = datetime.utcnow()
            print(f"Profile update diperbarui untuk user {supabase_user_id}")
        else:
            # Create new profile update entry
            profile_update = TaskProfileUpdate(
                profile_id=supabase_user_id,
                status=data.get("Status", "normal"),
                recommended_priority_slots=data.get("recommended_priority_slots", 3),
                motivational_quote=data.get("motivational_quote", "Keep pushing forward!"),
                mental_problem=data.get("mental_health_tip", {}).get("problem", "No specific issues detected"),
                mental_solution=data.get("mental_health_tip", {}).get("solution", "Continue with current habits")
            )
            db.add(profile_update)
            print(f"Profile update baru dibuat untuk user {supabase_user_id}")

        db.commit()

    except json.JSONDecodeError as e:
        print("Gagal parsing output AI ke JSON:", e)
        print(ai_output)
    except Exception as e:
        db.rollback()
        print("Error saat simpan ke DB:", e)


# =========================================================
# 5️⃣ Check if profile update is needed (twice per week)
# =========================================================
def should_run_profile_update(db, supabase_user_id):
    """Check if profile update should run (no update in last 3.5 days = twice per week)"""
    from datetime import datetime, timedelta

    # Get the most recent profile update for this user
    latest_update = db.query(TaskProfileUpdate).filter_by(profile_id=supabase_user_id).order_by(
        TaskProfileUpdate.created_at.desc()
    ).first()

    if not latest_update:
        # No previous update, should run
        return True

    # Check if it's been more than 3.5 days (twice per week = every 84 hours)
    time_since_last_update = datetime.utcnow() - latest_update.created_at.replace(tzinfo=None)
    return time_since_last_update > timedelta(hours=84)


# =========================================================
# 6️⃣ Main Logic: Generate Profile Update
# =========================================================
def main(supabase_user_id=None):
    """
    Generate profile update recommendations using AI
    Args:
        supabase_user_id: Optional user ID to process for specific user
    """
    model = generate_profile_update()
    db = SessionLocal()

    try:
        # 1. Ambil profil user
        profile = get_user_profile(db, supabase_user_id)
        if not profile:
            print(f"Tidak dapat menemukan profil untuk user: {supabase_user_id}")
            return

        # 2. Always run profile update when called (removed twice per week check)
        print(f"Profile update akan dijalankan untuk user {supabase_user_id}")

        # 3. Ambil top 5 task untuk konteks
        top_tasks = get_top_tasks(db, supabase_user_id)
        if not top_tasks:
            print(f"Tidak ada task dengan skor untuk user: {supabase_user_id}")
            return

        print(f"Ditemukan {len(top_tasks)} task dengan skor tertinggi untuk konteks.")

        # 4. Bentuk konteks prompt untuk AI
        context = {
            "user_profile": profile,
            "top_priority_tasks": top_tasks
        }

        # ⏱️ Mulai timer
        start_time = time.time()

        print("\nMengirim data ke AI untuk rekomendasi profile update...")
        response = model.generate_content(json.dumps(context))
        ai_output = response.text

        # ⏱️ Akhiri timer
        end_time = time.time()
        elapsed_time = end_time - start_time

        print("\n--- Jawaban AI ---")
        print(ai_output)
        print(f"\nWaktu eksekusi: {elapsed_time:.2f} detik")

        # 5. Simpan hasil ke database
        save_profile_update_to_db(db, ai_output, supabase_user_id)

        print("\nProses selesai. Rekomendasi profile update tersimpan di tabel 'task_profile_update'.")

    finally:
        db.close()


if __name__ == "__main__":
    # You can pass a specific user_id or run for all users
    import sys
    user_id = sys.argv[1] if len(sys.argv) > 1 else None
    main(user_id)