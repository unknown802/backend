class RoleService:

    ROLE_PERMISSIONS = {
        "GUEST": {
            "insights": True,
            "documents": False,
            "analytics": False,
            "technical_guidance": False
        },

        "CIVIL_ENGINEER": {
            "insights": True,
            "documents": True,
            "analytics": False,
            "technical_guidance": True
        },

        "ADMIN": {
            "insights": True,
            "documents": True,
            "analytics": True,
            "technical_guidance": False
        }
    }

    @staticmethod
    def get_permissions(role: str):

        role = role.upper()

        if role not in RoleService.ROLE_PERMISSIONS:
            raise ValueError(f"Invalid user role: {role}")

        return RoleService.ROLE_PERMISSIONS[role]