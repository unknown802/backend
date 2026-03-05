import ollama

from app.services.severity_service import SeverityService
from app.services.role_service import RoleService
from app.rag.retriever import retrieve_context
from app.utils.prompt_builder import PromptBuilder


class LLMService:

    @staticmethod
    def process_request(
        is_crack_detected: bool,
        severity_score: int,
        user_role: str,
        user_query: str,
        platform_context: str = "Web App",
    ):

        # severity interpretation
        severity_data = SeverityService.classify(severity_score)

        severity_level = severity_data["level"]
        risk_level = severity_data["risk"]
        recommended_action = severity_data["action"]

        # role permissions
        permissions = RoleService.get_permissions(user_role)

        # retrieve RAG context
        rag_context = retrieve_context(user_query)

        # build prompt
        prompt = PromptBuilder.build_prompt(
            is_crack_detected=is_crack_detected,
            severity_score=severity_score,
            severity_level=severity_level,
            risk_level=risk_level,
            recommended_action=recommended_action,
            user_role=user_role,
            permissions=permissions,
            user_query=user_query,
            rag_context=rag_context,
        )

        # call ollama
        response = ollama.generate(
            model="llama3",
            prompt=prompt,
            options={
                "temperature": 0.1,
                "num_predict": 250,
            },
        )

        return response["response"].strip()