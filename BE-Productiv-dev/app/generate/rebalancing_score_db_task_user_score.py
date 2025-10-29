# rebalance_all_tasks.py
import json
from app.database.db import SessionLocal
from app.database.db_content import ProfileUser, TaskUser, TaskUserScore
# from app.generate.generated_AI import generate_priority_task  # Commented out - using Llama
from app.generate.generated_AI_Llama import generate_priority_task
from datetime import datetime

def rebalance_all_tasks():
    db = SessionLocal()
    model = generate_priority_task()

    # Ambil profil user
    profile = db.query(ProfileUser).first()
    if not profile:
        print("❌ Tidak ada data profil user.")
        return

    profile_data = {
        "name": profile.name,
        "pekerjaan": profile.pekerjaan,
        "status": profile.status,
        "waktu_luang_harian": profile.waktu_luang_harian,
        "goals_utama": profile.goals_utama,
    }

    # Ambil semua task aktif (belum selesai)
    tasks = db.query(TaskUser).all()
    if not tasks:
        print("⚠️ Tidak ada task yang perlu direbalance.")
        return

    tasks_data = [
        {
            "task_name": t.task_name,
            "reason": t.reason,
            "target": t.target.strftime("%Y-%m-%d") if t.target else None
        }
        for t in tasks
    ]

    context = {
        "user_profile": profile_data,
        "tasks_to_score": tasks_data,
        "mode": "rebalance"
    }

    print("🧠 Menjalankan auto rebalancing...")
    response = model.generate_content(json.dumps(context))
    ai_output = response.text

    # Simpan hasil ke database
    clean_output = ai_output.strip().replace("```json", "").replace("```", "")
    data = json.loads(clean_output)

    for task in data.get("priority_tasks", []):
        task_name = task.get("task_name")
        score = round(task.get("priority_score", 0))
        reasoning = task.get("reasoning")

        task_entry = db.query(TaskUser).filter_by(task_name=task_name).first()
        if task_entry:
            new_score = TaskUserScore(
                task_id=task_entry.id,
                score=score,
                ai_reasoning=reasoning,
                status=False,
                due_date=task_entry.target
            )
            db.add(new_score)
            db.commit()
            print(f"✅ Rebalance: {task_name} = {score}")

    print("🎯 Auto rebalancing selesai.")
    db.close()

if __name__ == "__main__":
    rebalance_all_tasks()
