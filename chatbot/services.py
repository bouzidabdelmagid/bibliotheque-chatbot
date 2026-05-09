import google.generativeai as genai
from django.conf import settings
from .prompts import build_system_prompt


def configure_gemini():
    genai.configure(api_key=settings.GEMINI_API_KEY)


def get_chatbot_response(user_message: str) -> dict:
    try:
        configure_gemini()

        model = genai.GenerativeModel(
            model_name='models/gemini-2.5-flash-lite',
            system_instruction=build_system_prompt()
        )

        response = model.generate_content(user_message)

        return {
            'success': True,
            'response': response.text,
            'model': 'models/gemini-2.5-flash-lite'
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'response': "Désolé, je rencontre un problème technique. Réessayez plus tard."
        }