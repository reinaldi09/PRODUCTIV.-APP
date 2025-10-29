# | Tahap                       | Kapan dilakukan                                                  | Aksi                                                                   |
# | --------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------------- |
# | **1. Input task baru**      | Setiap kali user menambahkan task                                | AI hanya menilai task baru (Opsi B)                                    |
# | **2. Rebalancing periodik** | 1x per hari / per minggu (bisa lewat scheduler seperti cron/N8N) | AI menilai ulang semua task user (Opsi A) agar prioritas tetap sinkron |

import sys
import json
from datetime import datetime
from app.database.db import SessionLocal, engine, Base
from app.database.model import ProfileUser, TaskUser, Feedback
# from app.generate.generated_AI import generate_priority_task  # Commented out - using Llama
from app.generate.generated_AI_Llama import generate_priority_task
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

    # Get user feedback history
    feedbacks = []
    if supabase_user_id:
        user_feedbacks = db.query(Feedback).filter_by(profile_id=supabase_user_id).order_by(Feedback.created_at.desc()).limit(10).all()
        feedbacks = [{"feedback": f.feedback, "created_at": f.created_at.isoformat() if f.created_at else None} for f in user_feedbacks]

    return {
        "name": profile.name,
        "pekerjaan": profile.pekerjaan,
        "status": profile.status,
        "waktu_luang_harian": profile.waktu_luang_harian,
        "goals_utama": profile.goals_utama,
        "feedback_history": feedbacks,
    }


# =========================================================
# 3️⃣ Ambil task baru yang belum di-score
# =========================================================
def get_top_priority_tasks(db, supabase_user_id=None):
    """Ambil top 5 task dengan skor tertinggi untuk re-scoring"""
    query = db.query(TaskUser)
    if supabase_user_id:
        query = query.filter_by(profile_id=supabase_user_id)

    # Get top 5 tasks with highest scores that are not done (status != True)
    top_tasks = (
        query
        .filter(TaskUser.score.isnot(None))  # Have scores
        .filter(TaskUser.status != True)  # Only tasks that are NOT done (status is False or None)
        .order_by(TaskUser.score.desc())  # Highest score first
        .limit(5)
        .all()
    )

    print(f"Debug: Found {len(top_tasks)} top priority tasks for re-scoring context")
    for t in top_tasks:
        print(f"Debug: Top task - ID: {t.id}, Name: {t.task_name}, Score: {t.score}, Status: {t.status}")

    result = []
    for t in top_tasks:
        result.append({
            "id": str(t.id),
            "task_name": t.task_name,
            "reason": t.reason,
            "target": t.target.strftime("%Y-%m-%d") if t.target else None
        })
    return result

def get_unscored_tasks(db, supabase_user_id=None):
    """Ambil task dari TaskUser yang belum punya score (score masih null) dan status belum done"""
    # Filter tasks by user_id if provided
    query = db.query(TaskUser)
    if supabase_user_id:
        query = query.filter_by(profile_id=supabase_user_id)

    # Get tasks that have null score (unscored) and are not done (status != True)
    # Note: status can be None (not set) or False (not done), True means done
    unscored_tasks = (
        query
        .filter(TaskUser.score.is_(None))  # Use is_(None) for null check
        .filter((TaskUser.status.is_(None)) | (TaskUser.status != True))  # Include tasks where status is None or not True
        .order_by(TaskUser.created_at.desc())
        .all()
    )

    print(f"Debug: Found {len(unscored_tasks)} unscored tasks for user {supabase_user_id}")
    for t in unscored_tasks:
        print(f"Debug: Unscored task - ID: {t.id}, Name: {t.task_name}, Score: {t.score}")

    result = []
    for t in unscored_tasks:
        result.append({
            "id": str(t.id),
            "task_name": t.task_name,
            "reason": t.reason,
            "target": t.target.strftime("%Y-%m-%d") if t.target else None
        })
    return result


# =========================================================
# 4️⃣ Simpan hasil AI ke database
# =========================================================
def save_ai_result_to_db(db, ai_output: str, supabase_user_id=None):
    try:
        clean_output = ai_output.strip().replace("```json", "").replace("```", "")
        data = json.loads(clean_output)

        for task in data.get("priority_tasks", []):
            task_name = task.get("task_name")
            score = task.get("priority_score", 0)
            due_date_str = task.get("due_date")
            reasoning = task.get("reasoning")

            due_date = None
            if due_date_str:
                try:
                    due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
                except Exception:
                    print(f"Tidak bisa parse tanggal: {due_date_str}")

            # Get profile for the user - this should work since we already found it earlier
            profile = None
            try:
                profile = db.query(ProfileUser).filter_by(supabase_user_id=supabase_user_id).first()
            except Exception as profile_error:
                print(f"Error querying profile: {profile_error}")
                db.rollback()
                continue

            if not profile:
                print(f"Profile tidak ditemukan untuk user {supabase_user_id}")
                continue

            print(f"Debug: Using profile.id = {profile.id} for user {supabase_user_id}")

            try:
                # Find the existing task and update its score, ai_reasoning, etc.
                task_to_update = db.query(TaskUser).filter_by(
                    task_name=task_name,
                    profile_id=supabase_user_id
                ).first()

                if task_to_update:
                    task_to_update.score = score
                    task_to_update.ai_reasoning = reasoning
                    if due_date:
                        task_to_update.due_date = due_date
                    task_to_update.status = False  # Reset status when scoring
                    db.commit()
                    print(f"Skor tersimpan untuk task '{task_name}' ({score})")
                else:
                    print(f"Task '{task_name}' tidak ditemukan untuk update skor")
            except Exception as save_error:
                db.rollback()
                print(f"Gagal commit skor untuk task '{task_name}': {save_error}")
                continue

    except json.JSONDecodeError as e:
        print("Gagal parsing output AI ke JSON:", e)
        print(ai_output)
    except Exception as e:
        db.rollback()
        print("Error saat simpan ke DB:", e)


# =========================================================
# 5️⃣ Main Logic: Hybrid AI Scoring
# =========================================================
def main(supabase_user_id=None):
    """
    Generate priority scores for tasks using AI
    Args:
        supabase_user_id: Optional user ID to process tasks for specific user
    """
    model = generate_priority_task()
    db = SessionLocal()

    try:
        # Debug: Print all tasks in database for this user
        all_tasks = db.query(TaskUser).filter_by(profile_id=supabase_user_id).all()
        print(f"Debug: Total tasks in DB for user {supabase_user_id}: {len(all_tasks)}")
        for t in all_tasks:
            print(f"Debug: Task ID: {t.id}, Name: {t.task_name}, Score: {t.score}, Status: {t.status}, Profile: {t.profile_id}")

        # 1. Ambil profil user
        profile = get_user_profile(db, supabase_user_id)
        if not profile:
            print(f"Tidak dapat menemukan profil untuk user: {supabase_user_id}")
            return

        # 2. Ambil task yang belum di-score
        unscored_tasks = get_unscored_tasks(db, supabase_user_id)

        # Always include top 5 priority tasks for re-scoring context
        top_priority_tasks = get_top_priority_tasks(db, supabase_user_id)
        print(f"Including {len(top_priority_tasks)} top priority tasks for re-scoring context")
        # Add top priority tasks to unscored_tasks for re-evaluation
        unscored_tasks.extend(top_priority_tasks)

        if not unscored_tasks:
            print(f"No tasks to score for user: {supabase_user_id}")
            return

        print(f"Ditemukan {len(unscored_tasks)} task baru untuk di-score.")

        # 3. Ambil 5 task dengan skor tertinggi untuk konteks rebalancing
        try:
            top_scores_query = db.query(TaskUser).order_by(TaskUser.score.desc())
            if supabase_user_id:
                # Filter top scores by user if specified
                top_scores_query = top_scores_query.filter_by(profile_id=supabase_user_id)

            # Only get tasks that have scores (not null)
            top_scores_query = top_scores_query.filter(TaskUser.score.isnot(None))
            top_scores = top_scores_query.limit(5).all()
        except Exception as e:
            print(f"Warning: Error getting top scores: {str(e).encode('utf-8', errors='replace').decode('utf-8')}")
            top_scores = []  # Continue without top scores if there's an error

        relevant_tasks = []
        for s in top_scores:
            # Find task by name and user_id since TaskUser now uses task_name
            task = db.query(TaskUser).filter_by(task_name=s.task_name, profile_id=supabase_user_id).first()
            if task and task.status != True:  # Only include tasks that are not done
                relevant_tasks.append({
                    "id": str(task.id),  # 🧩 FIX: ubah UUID jadi string
                    "task_name": task.task_name,
                    "reason": task.reason,
                    "target": task.target.strftime("%Y-%m-%d") if task.target else None,
                    "last_score": float(s.score),  # Convert Decimal to float for JSON serialization
                    "status": task.status  # Include status for AI context
                })

        print(f"Mengambil {len(relevant_tasks)} task dengan skor tertinggi sebagai konteks rebalancing.")

        # 4. Bentuk konteks prompt untuk AI
        # All tasks in unscored_tasks need to be scored by AI
        context = {
            "user_profile": profile,
            "tasks_to_score": unscored_tasks,        # All tasks that need scoring (new + existing for re-scoring)
            "top_priority_reference": relevant_tasks  # Reference for consistency
        }

        # ⏱️ Mulai timer
        start_time = time.time()

        print("\nMengirim data ke AI untuk penentuan prioritas...")
        response = model.generate_content(json.dumps(context))
        ai_output = response.text

        # ⏱️ Akhiri timer
        end_time = time.time()
        elapsed_time = end_time - start_time

        print("\n--- Jawaban AI ---")
        print(ai_output)
        print(f"\nWaktu eksekusi: {elapsed_time:.2f} detik")

        # 5. Simpan skor ke database
        save_ai_result_to_db(db, ai_output, supabase_user_id)

        print("\nProses selesai. Skor tersimpan di tabel 'task_user_score'.")

    finally:
        db.close()


if __name__ == "__main__":
    # You can pass a specific user_id or run for all users
    import sys
    user_id = sys.argv[1] if len(sys.argv) > 1 else None
    main(user_id)
