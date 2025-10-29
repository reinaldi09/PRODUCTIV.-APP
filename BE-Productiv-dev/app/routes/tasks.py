from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Union
from app.database.db import SessionLocal
from app.database.model import ProfileUser, TaskUser
from app.auth.dependencies import get_current_user
import subprocess
import sys
import os

router = APIRouter()

# ✅ Model untuk request body
class TaskRequest(BaseModel):
    task_name: str
    due_date: str | None = None
    reasoning: str | None = None
    category: str | None = None
    task_id: str | None = None  # Frontend sends this
    source: int | None = None   # Frontend sends this

    class Config:
        extra = "ignore"  # Allow extra fields without validation error

class AISuggestRequest(BaseModel):
    rawInput: str
    source: int = 2  # AI-generated

    class Config:
        extra = "ignore"

class UpdateDueDateRequest(BaseModel):
    task_id: str
    due_date: str
    action: str = "extend_due_date"

class UpdateTaskStatusRequest(BaseModel):
    task_id: str
    status: str  # "done" or "pending"
    due_date: str | None = None
    completed_date: str | None = None


def handle_ai_suggestion(data: AISuggestRequest, current_user_id: str):
    """Handle AI-generated task suggestions"""
    print(f"🤖 Processing AI suggestion: {data.rawInput[:100]}...")

    try:
        # Import the AI generation function
        # from app.generate.generated_AI import generate_task  # Commented out - using Llama
        from app.generate.generated_AI_Llama import generate_task

        # Create AI model instance
        model = generate_task()

        # Generate tasks using AI
        print("🧠 Calling AI to generate tasks...")
        response = model.generate_content(data.rawInput)
        ai_output = response.text

        print("✅ AI response received")
        print(f"AI Output: {ai_output[:200]}...")

        # Parse AI response (assuming it returns JSON with single task and score)
        import json
        try:
            clean_output = ai_output.strip().replace("```json", "").replace("```", "")
            ai_data = json.loads(clean_output)

            print(f"📋 AI response parsed: {ai_data}")

            # Extract single task data from AI response
            task_name = ai_data.get("task_name", data.rawInput[:50] + "...")  # Fallback to truncated input
            priority_score = ai_data.get("priority_score", 5.0)
            due_date_str = ai_data.get("due_date")
            reasoning = ai_data.get("reasoning", "")

            # Parse due_date if provided
            due_date = None
            if due_date_str:
                try:
                    from datetime import datetime
                    due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
                    print(f"📅 Parsed AI due_date: {due_date}")
                except ValueError:
                    print(f"⚠️ Invalid AI due_date format: {due_date_str}")

            # Save the single AI-generated task to database
            db = SessionLocal()
            try:
                profile = db.query(ProfileUser).filter_by(supabase_user_id=current_user_id).first()
                if not profile:
                    print(f"❌ Profile not found for user: {current_user_id}")
                    return {
                        "success": False,
                        "message": "Profile not found",
                        "ai_response": ai_data
                    }

                # Create single task in database
                new_task = TaskUser(
                    profile_id=current_user_id,
                    task_name=task_name,
                    reason=reasoning,
                    target=due_date,
                    score=priority_score  # Use the AI-generated score
                )
                db.add(new_task)
                db.commit()
                db.refresh(new_task)

                print(f"✅ AI task saved: {new_task.task_name}")

                # The score is already saved in the TaskUser record above, no need for separate entry
                print(f"✅ AI score saved: {priority_score} for task '{task_name}'")

                # Trigger re-scoring of top priority tasks
                try:
                    print(f"🤖 Starting re-scoring of top priority tasks for user: {current_user_id}")
                    script_path = os.path.join(os.path.dirname(__file__), '..', 'generate', 'put_db_task_user_score_hybrid-re-scoring.py')
                    project_root = os.path.join(os.path.dirname(__file__), '..', '..')
                    env = os.environ.copy()
                    env['PYTHONPATH'] = project_root
                    result = subprocess.run([
                        sys.executable, script_path, current_user_id
                    ], capture_output=True, text=True, timeout=60, cwd=project_root, env=env)

                    if result.returncode == 0:
                        print(f"✅ Re-scoring completed for user: {current_user_id}")
                        if result.stdout:
                            print(f"Re-scoring Output: {result.stdout.strip()}")
                    else:
                        print(f"⚠️ Re-scoring failed (exit code {result.returncode})")
                        if result.stderr:
                            print(f"Error output: {result.stderr.strip()}")

                except subprocess.TimeoutExpired:
                    print(f"⚠️ Re-scoring timed out")
                except Exception as rescore_error:
                    print(f"⚠️ Re-scoring error: {rescore_error}")

                return {
                    "success": True,
                    "message": f"AI generated task with priority score {priority_score}",
                    "task": {
                        "id": str(new_task.id),
                        "task_name": new_task.task_name,
                        "reason": new_task.reason,
                        "due_date": new_task.target.isoformat() if new_task.target else None,
                        "priority_score": priority_score
                    },
                    "source": "ai"
                }

            finally:
                db.close()

        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse AI response as JSON: {e}")
            return {
                "success": False,
                "message": "AI response format error",
                "error": str(e),
                "raw_response": ai_output[:500]
            }

    except Exception as e:
        print(f"❌ AI suggestion error: {e}")
        return {
            "success": False,
            "message": "AI suggestion failed",
            "error": str(e)
        }


@router.post("/add-task")
def add_task(data: Union[TaskRequest, AISuggestRequest], current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Adding task for user: {current_user_id}")
    print(f"📥 Received task data: {data.dict()}")
    print(f"📥 Raw data type: {type(data)}")
    print(f"📥 Data fields: {data.__dict__ if hasattr(data, '__dict__') else 'No __dict__'}")

    # Check if this is an AI suggestion request
    if hasattr(data, 'rawInput') and data.rawInput:
        print("🤖 AI suggestion request detected")
        return handle_ai_suggestion(data, current_user_id)

    # Handle manual task creation
    print("📝 Manual task creation")
    db = SessionLocal()
    try:
        profile = db.query(ProfileUser).filter_by(supabase_user_id=current_user_id).first()
        if not profile:
            print(f"❌ Profile not found for user: {current_user_id}")
            raise HTTPException(status_code=404, detail="Profile not found")

        # Parse due_date if provided
        due_date = None
        if data.due_date:
            try:
                from datetime import datetime
                due_date = datetime.strptime(data.due_date, "%Y-%m-%d").date()
                print(f"📅 Parsed due_date: {due_date}")
            except ValueError as e:
                print(f"❌ Invalid due_date format: {data.due_date}, error: {e}")
                raise HTTPException(status_code=400, detail="Format due_date salah (gunakan YYYY-MM-DD)")

        new_task = TaskUser(
            profile_id=current_user_id,  # Use current_user_id directly
            task_name=data.task_name,
            reason=data.reasoning or "",
            target=due_date,
            score=None  # Use None instead of 0.0 to indicate unscored
        )
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        print(f"✅ Task created with ID: {new_task.id}")

        # Generate AI scores for the new task using subprocess
        try:
            print(f"🤖 Starting AI scoring for user: {current_user_id}")
            # Run the AI scoring script as a subprocess
            script_path = os.path.join(os.path.dirname(__file__), '..', 'generate', 'put_db_task_user_score_hybrid-re-scoring.py')
            project_root = os.path.join(os.path.dirname(__file__), '..', '..')
            env = os.environ.copy()
            env['PYTHONPATH'] = project_root  # Add project root to Python path
            result = subprocess.run([
                sys.executable, script_path, current_user_id
            ], capture_output=True, text=True, timeout=60, cwd=project_root, env=env)  # 60 second timeout

            if result.returncode == 0:
                print(f"✅ AI scoring completed for user: {current_user_id}")
                # Print stdout to see the AI output
                if result.stdout:
                    print(f"AI Output: {result.stdout.strip()}")
            else:
                print(f"⚠️ AI scoring failed (exit code {result.returncode})")
                # Print stderr to see what went wrong
                if result.stderr:
                    print(f"Error output: {result.stderr.strip()}")

        except subprocess.TimeoutExpired:
            print(f"⚠️ AI scoring timed out")
        except Exception as score_error:
            print(f"⚠️ AI scoring error: {score_error}")
            # Don't fail the task creation if scoring fails

        return {
            "success": True,
            "message": f"Task '{new_task.task_name}' berhasil disimpan untuk {profile.name or 'user'}.",
            "task_id": str(new_task.id)
        }

    except Exception as e:
        db.rollback()
        print(f"❌ Error adding task: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal menyimpan task: {e}")
    finally:
        db.close()


@router.get("/tasks")
def get_tasks(current_user_id: str = Depends(get_current_user)):
    db = SessionLocal()
    try:
        # Get tasks for the authenticated user
        tasks = db.query(TaskUser).filter_by(profile_id=current_user_id).all()

        # Format tasks for frontend, including scores from TaskUser
        task_list = []
        for task in tasks:
            # Get the score for this task
            score_entry = db.query(TaskUser).filter_by(
                task_name=task.task_name,
                profile_id=current_user_id
            ).first()

            task_data = {
                "id": str(task.id),
                "task_name": task.task_name,
                "reason": task.reason,
                "due_date": task.target.isoformat() if task.target else None,
                "created_at": task.created_at.isoformat() if task.created_at else None,
                "updated_at": task.updated_at.isoformat() if task.updated_at else None,
                "score": score_entry.score if score_entry else None,
                "ai_reasoning": score_entry.ai_reasoning if score_entry else None,
                "status": task.status
            }
            task_list.append(task_data)

        return {
            "success": True,
            "tasks": task_list,
            "total": len(task_list)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal mengambil tasks: {e}")
    finally:
        db.close()


@router.post("/task-done")
def update_task_status(data: UpdateTaskStatusRequest, current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Updating task status for user: {current_user_id}")
    print(f"📥 Received data: {data.dict()}")

    # Validate task_id is not undefined or empty
    if not data.task_id or data.task_id == "undefined":
        print(f"❌ Invalid task_id received: {data.task_id}")
        raise HTTPException(status_code=400, detail="Invalid task_id provided")

    db = SessionLocal()
    try:
        # First, find the task in TaskUser to get the task_name
        task = db.query(TaskUser).filter_by(id=data.task_id, profile_id=current_user_id).first()
        if not task:
            print(f"❌ Task not found for user: {current_user_id}")
            raise HTTPException(status_code=404, detail="Task not found")

        # Update the status in TaskUser table
        score_entry = db.query(TaskUser).filter_by(
            task_name=task.task_name,
            profile_id=current_user_id
        ).first()

        if not score_entry:
            print(f"❌ Score entry not found for task: {task.task_name}")
            raise HTTPException(status_code=404, detail="Task score entry not found")

        # Convert status to boolean for database
        # "done" -> True, "pending" -> False
        status_bool = data.status == "done"
        score_entry.status = status_bool

        # Update due_date if provided
        if data.due_date:
            try:
                from datetime import datetime
                due_date = datetime.strptime(data.due_date, "%Y-%m-%d").date()
                score_entry.due_date = due_date
                task.target = due_date  # Also update in TaskUser
                print(f"📅 Updated due_date: {due_date}")
            except ValueError as e:
                print(f"⚠️ Invalid due_date format: {data.due_date}, error: {e}")

        db.commit()

        status_text = "selesai" if status_bool else "belum selesai"
        print(f"✅ Task status updated to {status_text} for task: {task.task_name}")

        return {
            "success": True,
            "message": f"Status task '{task.task_name}' berhasil diubah menjadi {status_text}."
        }

    except Exception as e:
        db.rollback()
        print(f"❌ Error updating task status: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal mengubah status task: {e}")
    finally:
        db.close()


@router.post("/update-due-date")
def update_due_date(data: UpdateDueDateRequest, current_user_id: str = Depends(get_current_user)):
    print(f"🔍 Updating due date for user: {current_user_id}")
    print(f"📥 Received data: {data.dict()}")

    db = SessionLocal()
    try:
        # First, find the task in TaskUser to get the task_name
        task = db.query(TaskUser).filter_by(id=data.task_id, profile_id=current_user_id).first()
        if not task:
            print(f"❌ Task not found for user: {current_user_id}")
            raise HTTPException(status_code=404, detail="Task not found")

        # Parse the new due date
        try:
            from datetime import datetime
            new_due_date = datetime.strptime(data.due_date, "%Y-%m-%d").date()
            print(f"📅 Parsed new due_date: {new_due_date}")
        except ValueError as e:
            print(f"❌ Invalid due_date format: {data.due_date}, error: {e}")
            raise HTTPException(status_code=400, detail="Format due_date salah (gunakan YYYY-MM-DD)")

        # Update the due date in TaskUser
        task.target = new_due_date
        db.commit()

        # Update the due date in TaskUser table
        score_entry = db.query(TaskUser).filter_by(
            task_name=task.task_name,
            profile_id=current_user_id
        ).first()

        if score_entry:
            score_entry.due_date = new_due_date
            db.commit()
            print(f"✅ Updated due date in TaskUser for task: {task.task_name}")
        else:
            print(f"⚠️ No score entry found for task: {task.task_name}, only updated TaskUser")

        print(f"✅ Due date updated successfully for task: {task.task_name}")

        return {
            "success": True,
            "message": f"Due date berhasil diperpanjang ke {data.due_date} untuk task '{task.task_name}'."
        }

    except Exception as e:
        db.rollback()
        print(f"❌ Error updating due date: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal memperpanjang due date: {e}")
    finally:
        db.close()