"""
MedSaarthi AI
Chat Service

Coordinates prompt creation and AI response generation.
"""

from app.ai.prompt_manager import PromptManager
from app.ai.gemini_client import GeminiClient
from app.core.logger import logger
from app.ai.formatter import formatter
from app.ai.safety import safety_manager
from app.ai.conversation import conversation_manager
from app.services.followup_service import FollowupService
from app.ai.profile import profile_manager
from app.ai.report_memory import report_memory
from app.rag.service import rag_service
from app.rag.prompt import build_rag_instruction


# Added to the prompt so the model also treats the message as urgent.
EMERGENCY_NOTE = """
This may be a medical emergency.
Strongly advise the user to seek immediate emergency medical care.
Do not diagnose with certainty.
"""

# Prepended by the backend itself. Safety-critical text must not depend on
# the model choosing to include it, because LLM output is not guaranteed.
EMERGENCY_BANNER = (
    "**This may be a medical emergency.** Call your local emergency number "
    "now (112 in India) or go to the nearest emergency room. "
    "Do not wait for an online answer.\n\n"
)


class ChatService:
    """
    Main business logic for AI chat.
    """

    def __init__(self):
        self.prompt_manager = PromptManager()
        self.gemini_client = GeminiClient()
        self.followup_service = FollowupService()

    def generate_response(self, session_id: str, user_message: str) -> str:
        """
        Generate an AI response for the user's message.
        """

        logger.info("Generating AI response...")

        conversation_manager.add_message(session_id, "User", user_message)
        profile_manager.update(session_id, user_message)

        history = conversation_manager.get_context(session_id)
        profile = profile_manager.get_profile(session_id)
        last_report = report_memory.get(session_id)

        # Decide once, up front, for BOTH branches below.
        high_risk = safety_manager.is_high_risk(user_message)
        is_first_message = (
            conversation_manager.count_user_messages(session_id) <= 1
        )

        if is_first_message:
            # Retrieve trusted medical knowledge for grounding
            rag_context, rag_results = rag_service.build_context(
                user_message,
                top_k=4
            )

            prompt = self.prompt_manager.build_chat_prompt(
                user_message=user_message,
                conversation_history=history,
                user_profile=profile,
                last_report=last_report
            )
            prompt += build_rag_instruction(rag_context)

            if high_risk:
                prompt += EMERGENCY_NOTE

            response = self.gemini_client.generate_response(prompt)
            response = rag_service.append_sources(response, rag_results)

        else:
            response = self.followup_service.generate_followup(
                session_id=session_id,
                user_message=user_message,
                extra_instructions=EMERGENCY_NOTE if high_risk else ""
            )

        if high_risk:
            response = EMERGENCY_BANNER + response

        formatted_response = formatter.format_chat_response(response)
        conversation_manager.add_message(
            session_id,
            "Assistant",
            formatted_response
        )

        logger.info("AI response generated successfully.")

        return response


# Global instance
chat_service = ChatService()
