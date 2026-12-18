from fastapi import APIRouter, Depends

from app.models.user import User

from app.api.auth import require_roles


router = APIRouter(
    prefix="/secure",
    tags=["Role-Based Access Control"]
)


# =========================================
# RESEARCHER ACCESS
# =========================================

@router.get("/research")
def researcher_access(
    current_user: User = Depends(
        require_roles(
            "researcher",
            "manager",
            "admin"
        )
    )
):

    return {
        "message": "Research access granted.",
        "username": current_user.username,
        "role": current_user.role
    }


# =========================================
# MANAGER ACCESS
# =========================================

@router.get("/review-queue")
def manager_access(
    current_user: User = Depends(
        require_roles(
            "manager",
            "admin"
        )
    )
):

    return {
        "message": "Research review access granted.",
        "username": current_user.username,
        "role": current_user.role
    }


# =========================================
# ADMINISTRATOR ACCESS
# =========================================

@router.get("/admin")
def administrator_access(
    current_user: User = Depends(
        require_roles("admin")
    )
):

    return {
        "message": "Administrator access granted.",
        "username": current_user.username,
        "role": current_user.role
    }