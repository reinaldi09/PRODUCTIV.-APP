from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.database.db import SessionLocal
from app.database.model import Feedback
from app.auth.dependencies import get_current_user

router = APIRouter()

# ✅ Model untuk request body
class FeedbackRequest(BaseModel):
    feedback: str


@router.post("/feedback")
def save_feedback(data: FeedbackRequest, current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Saving feedback for user: {current_user_id}")
    print(f"📥 Received feedback: {data.feedback[:100]}...")

    db = SessionLocal()
    try:
        # Create feedback entry
        feedback_entry = Feedback(
            profile_id=current_user_id,
            feedback=data.feedback
        )
        db.add(feedback_entry)
        db.commit()
        db.refresh(feedback_entry)

        print(f"✅ Feedback saved successfully with ID: {feedback_entry.id}")

        return {
            "success": True,
            "message": "Feedback berhasil dikirim."
        }

    except Exception as e:
        db.rollback()
        print(f"❌ Error saving feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal mengirim feedback: {e}")
    finally:
        db.close()