from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.database.db import SessionLocal
from app.database.model import ProfileUser
from app.auth.dependencies import get_current_user

router = APIRouter()

# ✅ Model untuk request body
class GoalUpdateRequest(BaseModel):
    goalId: str
    title: str
    description: str | None = None
    progress: int = 0
    status: str = "in_progress"
    target_date: str | None = None
    action: str = "update_goal"
    task_id: int = 1


@router.post("/goals")
def update_goal(goal: GoalUpdateRequest, current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Updating goal for user: {current_user_id}")
    print(f"📥 Received goal data: {goal.dict()}")
    db = SessionLocal()
    try:
        profile = db.query(ProfileUser).filter_by(supabase_user_id=current_user_id).first()
        if not profile:
            print(f"❌ Profile not found for user: {current_user_id}")
            raise HTTPException(status_code=404, detail="Profile not found")

        # Update goal fields in profile
        profile.goals_utama = goal.title
        profile.description = goal.description
        profile.progress = goal.progress
        profile.goal_status = goal.status

        # Parse target_date if provided
        if goal.target_date:
            try:
                from datetime import datetime
                profile.target_date = datetime.strptime(goal.target_date, "%Y-%m-%d").date()
                print(f"📝 Updated target_date to: {goal.target_date}")
            except ValueError:
                print(f"⚠️ Invalid target_date format: {goal.target_date}")

        print(f"📝 Updated goals_utama to: {goal.title}")
        print(f"📝 Updated description to: {goal.description}")
        print(f"📝 Updated progress to: {goal.progress}")
        print(f"📝 Updated goal_status to: {goal.status}")

        db.commit()
        print(f"✅ Goal updated successfully for user: {current_user_id}")

        return {"success": True, "message": f"Goal '{goal.title}' berhasil disimpan untuk {profile.name or 'user'}."}

    except Exception as e:
        db.rollback()
        print(f"❌ Error updating goal: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal menyimpan goal: {e}")
    finally:
        db.close()


@router.get("/goals")
def get_goals(current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Getting goals for user: {current_user_id}")
    db = SessionLocal()
    try:
        # For now, return the user's main goal from their profile
        # You can expand this later to include specific goals/tasks
        profile = db.query(ProfileUser).filter_by(supabase_user_id=current_user_id).first()
        if not profile:
            print(f"❌ Profile not found for user: {current_user_id}")
            raise HTTPException(status_code=404, detail="Profile not found")

        print(f"✅ Found goals for profile: {profile.name}")
        return {
            "success": True,
            "goals": [
                {
                    "id": "main_goal",
                    "title": profile.goals_utama or "No goal set",
                    "description": profile.description or f"Status: {profile.status or 'Not set'}, Daily free time: {profile.waktu_luang_harian or 0} hours",
                    "status": profile.goal_status or "not_started",
                    "progress": profile.progress or 0,
                    "target_date": profile.target_date.isoformat() if profile.target_date else None
                }
            ]
        }
    except Exception as e:
        print(f"❌ Error getting goals: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal mengambil goals: {e}")
    finally:
        db.close()