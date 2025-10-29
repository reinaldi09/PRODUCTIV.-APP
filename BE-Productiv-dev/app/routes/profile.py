from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.database.db import SessionLocal
from app.database.model import ProfileUser, TaskProfileUpdate
from app.auth.dependencies import get_current_user
import subprocess
import sys
import os

router = APIRouter()

# ✅ Model untuk request body
class ProfileCreateRequest(BaseModel):
    supabase_user_id: str
    email: str

class ProfileUpdateRequest(BaseModel):
    name: str | None = None
    pekerjaan: str | None = None
    status: str | None = None
    waktu_luang_harian: int | None = None
    goals_utama: str | None = None


@router.post("/create-profile")
def create_profile(profile: dict):
    print(f"🔍 Creating profile for user: {profile['supabase_user_id']}")
    # print(f"🔍 Creating profile for user: {profile.supabase_user_id}")
    db = SessionLocal()
    try:
        # Check if profile already exists
        # existing = db.query(ProfileUser).filter_by(supabase_user_id=profile.supabase_user_id).first()
        existing = db.query(ProfileUser).filter_by(supabase_user_id=profile['supabase_user_id']).first()

        if existing:
            print(f"✅ Profile already exists for user: {profile['supabase_user_id']}")
            return {"success": True, "message": "Profile already exists"}

        # Create new profile with minimal data
        new_profile = ProfileUser(
            # supabase_user_id=profile.supabase_user_id,
            # email=profile.email,
            supabase_user_id=profile['supabase_user_id'],
            email=profile['email'],
            # Leave other fields empty/NULL
            name=None,
            pekerjaan=None,
            status=None,
            waktu_luang_harian=None,
            goals_utama=None
        )

        db.add(new_profile)
        db.commit()
        print(f"✅ Profile created successfully for user: {profile['supabase_user_id']}")

        return {"success": True, "message": "Profile created successfully"}

    except Exception as e:
        db.rollback()
        print(f"❌ Error creating profile: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create profile: {e}")
    finally:
        db.close()


@router.post("/update-profile")
def update_profile(profile_data: ProfileUpdateRequest, current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Updating profile for user: {current_user_id}")
    print(f"📥 Received data: {profile_data.dict()}")
    db = SessionLocal()
    try:
        profile = db.query(ProfileUser).filter_by(supabase_user_id=current_user_id).first()
        if not profile:
            print(f"❌ Profile not found for user: {current_user_id}")
            raise HTTPException(status_code=404, detail="Profile not found")

        # Update profile fields if provided
        if profile_data.name is not None:
            profile.name = profile_data.name
            print(f"📝 Updated name: {profile_data.name}")
        if profile_data.pekerjaan is not None:
            profile.pekerjaan = profile_data.pekerjaan
            print(f"📝 Updated pekerjaan: {profile_data.pekerjaan}")
        if profile_data.status is not None:
            profile.status = profile_data.status
            print(f"📝 Updated status: {profile_data.status}")
        if profile_data.waktu_luang_harian is not None:
            profile.waktu_luang_harian = profile_data.waktu_luang_harian
            print(f"📝 Updated waktu_luang_harian: {profile_data.waktu_luang_harian}")
        if profile_data.goals_utama is not None:
            profile.goals_utama = profile_data.goals_utama
            print(f"📝 Updated goals_utama: {profile_data.goals_utama}")

        db.commit()
        print(f"✅ Profile updated successfully for user: {current_user_id}")

        # Generate AI profile update after profile changes
        try:
            print(f"🤖 Starting AI profile update for user: {current_user_id}")
            # Run the AI profile update script as a subprocess
            script_path = os.path.join(os.path.dirname(__file__), '..', 'generate', 'put_db_profile_update.py')
            project_root = os.path.join(os.path.dirname(__file__), '..', '..')
            env = os.environ.copy()
            env['PYTHONPATH'] = project_root  # Add project root to Python path
            result = subprocess.run([
                sys.executable, script_path, current_user_id
            ], capture_output=True, text=True, timeout=60, cwd=project_root, env=env)  # 60 second timeout

            if result.returncode == 0:
                print(f"✅ AI profile update completed for user: {current_user_id}")
                # Print stdout to see the AI output
                if result.stdout:
                    print(f"AI Profile Update Output: {result.stdout.strip()}")
            else:
                print(f"⚠️ AI profile update failed (exit code {result.returncode})")
                # Print stderr to see what went wrong
                if result.stderr:
                    print(f"Error output: {result.stderr.strip()}")

        except subprocess.TimeoutExpired:
            print(f"⚠️ AI profile update timed out")
        except Exception as profile_update_error:
            print(f"⚠️ AI profile update error: {profile_update_error}")
            # Don't fail the profile update if AI update fails

        return {"success": True, "message": "Profile updated successfully"}

    except Exception as e:
        db.rollback()
        print(f"❌ Error updating profile: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update profile: {e}")
    finally:
        db.close()


@router.get("/profile")
def get_profile(current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Getting profile for user: {current_user_id}")
    db = SessionLocal()
    try:
        profile = db.query(ProfileUser).filter_by(supabase_user_id=current_user_id).first()
        if not profile:
            print(f"❌ Profile not found for user: {current_user_id}")
            raise HTTPException(status_code=404, detail="Profile not found")

        # Get latest AI recommendations
        latest_update = db.query(TaskProfileUpdate).filter_by(
            profile_id=current_user_id
        ).order_by(TaskProfileUpdate.created_at.desc()).first()

        print(f"✅ Found profile: {profile.name}")

        # Prepare response data in the format expected by frontend
        profile_data = {
            "name": profile.name or "User",
            "category": profile.pekerjaan or "Not specified",
            "status": profile.status or "None",
            "mental_problem": latest_update.mental_problem if latest_update else "No specific issues detected",
            "motivational_quote": latest_update.motivational_quote if latest_update else "Keep pushing forward!",
            "mental_solution": latest_update.mental_solution if latest_update else "Continue with current habits",
            "recommended_priority_slots": latest_update.recommended_priority_slots if latest_update else 3
        }

        return {"tasks": [profile_data]}

    except Exception as e:
        print(f"❌ Error getting profile: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal mengambil profile: {e}")
    finally:
        db.close()


@router.get("/profile-recommendations")
def get_profile_recommendations(current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Getting profile recommendations for user: {current_user_id}")
    db = SessionLocal()
    try:
        # Get latest AI recommendations
        latest_update = db.query(TaskProfileUpdate).filter_by(
            profile_id=current_user_id
        ).order_by(TaskProfileUpdate.created_at.desc()).first()

        if not latest_update:
            print(f"⚠️ No AI recommendations found for user: {current_user_id}")
            return {
                "success": True,
                "ai_recommendations": None
            }

        print(f"✅ Found AI recommendations for user: {current_user_id}")
        return {
            "success": True,
            "ai_recommendations": {
                "status": latest_update.status,
                "recommended_priority_slots": latest_update.recommended_priority_slots,
                "motivational_quote": latest_update.motivational_quote,
                "mental_problem": latest_update.mental_problem,
                "mental_solution": latest_update.mental_solution,
                "created_at": latest_update.created_at.isoformat() if latest_update.created_at else None
            }
        }

    except Exception as e:
        print(f"❌ Error getting profile recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal mengambil rekomendasi profile: {e}")
    finally:
        db.close()