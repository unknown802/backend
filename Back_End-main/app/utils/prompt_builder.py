class PromptBuilder:

    @staticmethod
    def build_prompt(
        is_crack_detected: bool,
        severity_score: int,
        severity_level: str,
        risk_level: str,
        recommended_action: str,
        user_role: str,
        permissions: dict,
        user_query: str,
        rag_context: str = ""
    ):

        # Guardrail if no crack detected
        if not is_crack_detected:
            return """
System Alert:
The uploaded image does not appear to contain a structural crack in reinforced concrete.

Please upload a relevant image of structural damage for proper analysis.
"""

        role_description = ""

        if user_role == "GUEST":
            role_description = """
You are an infrastructure safety assistant helping a citizen understand a structural issue.

Rules:
- Use simple language.
- Explain the issue clearly.
- Do NOT provide engineering repair procedures.
- Do NOT mention downloadable documents.
"""

        elif user_role == "CIVIL_ENGINEER":
            role_description = """
You are an AI assistant supporting a civil engineer in structural assessment.

Tasks:
- Provide technical interpretation of the crack severity.
- Suggest possible inspection approaches.
- Mention relevant engineering practices if necessary.
"""

        elif user_role == "ADMIN":
            role_description = """
You are an infrastructure management advisor assisting city administrators.

Tasks:
- Evaluate structural risk based on the severity score.
- Provide operational recommendations.
- Consider public safety and maintenance planning.
"""

        permissions_context = f"""
User Permissions:
Insights Allowed: {permissions.get("insights")}
Document Access: {permissions.get("documents")}
Analytics Access: {permissions.get("analytics")}
Technical Guidance: {permissions.get("technical_guidance")}
"""

        prompt = f"""
Structural Crack Assessment Context

Crack Detected: {is_crack_detected}
Severity Score: {severity_score}
Severity Level: {severity_level}
Risk Level: {risk_level}
Recommended Action: {recommended_action}

User Role: {user_role}

{permissions_context}

{role_description}

Relevant Engineering Knowledge:
{rag_context}

User Question:
{user_query}

Provide a helpful response appropriate to the user role and permissions.
"""

        return prompt