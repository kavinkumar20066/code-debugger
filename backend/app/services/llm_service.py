# =============================================================================
# backend/app/services/llm_service.py
# =============================================================================
import logging
import httpx
import asyncio
from langchain_core.prompts import PromptTemplate
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

SYSTEM_PROMPT_FULL = """You are an elite Staff Software Architect.
Analyze this code error. Provide a clear, step-by-step explanation of the root cause, and then provide the fully corrected code.

Code:
{code}

Error:
{error_text}

Language: {language}

Complexity context (determined via AST):
Time Complexity: {time_complexity}
Space Complexity: {space_complexity}
Explanation: {complexity_explanation}

Respond in Markdown. Wrap the fixed code in a proper code block.
"""

SYSTEM_PROMPT_EXPLANATION = """You are an elite Staff Software Architect.
Analyze this code error and provide a clear, step-by-step explanation of the root cause in plain English.

Code:
{code}

Error:
{error_text}

Language: {language}

Complexity context (determined via AST):
Time Complexity: {time_complexity}
Space Complexity: {space_complexity}
Explanation: {complexity_explanation}

Respond in Markdown. Explain what went wrong and why, but do NOT provide any fixed code or code blocks.
"""

class LLMService:
    def __init__(self):
        self._llm = None
        
    def _init_llm(self):
        if self._llm:
            return

        provider = settings.llm_provider.lower()
        if provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI
            self._llm = ChatGoogleGenerativeAI(
                model=settings.gemini_model_name or settings.llm_model_name,
                google_api_key=settings.gemini_api_key,
                temperature=0.1
            )
        elif provider == "openai":
            from langchain_openai import ChatOpenAI
            self._llm = ChatOpenAI(
                model=settings.openai_model_name or settings.llm_model_name,
                openai_api_key=settings.openai_api_key,
                temperature=0.1
            )
        elif provider in ("huggingface", "hf"):
            # For Hugging Face we call the Inference API directly via httpx.
            # We don't need an LLM object here, but mark provider as supported.
            self._llm = "huggingface"
        elif provider == "groq":
            from langchain_groq import ChatGroq
            self._llm = ChatGroq(
                model=settings.groq_model_name or settings.llm_model_name,
                groq_api_key=settings.groq_api_key,
                temperature=0.1
            )
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")

    async def generate_solution(self, code: str, error_text: str, language: str, complexity_data: dict) -> tuple[str, str]:
        # Select prompt based on AI mode
        ai_mode = settings.ai_mode.lower()
        system_prompt = SYSTEM_PROMPT_FULL if ai_mode == "full" else SYSTEM_PROMPT_EXPLANATION
        
        prompt = PromptTemplate.from_template(system_prompt)
        formatted_prompt = prompt.format(
            code=code,
            error_text=error_text,
            language=language,
            time_complexity=complexity_data.get("time_complexity", "O(?)"),
            space_complexity=complexity_data.get("space_complexity", "O(?)"),
            complexity_explanation=complexity_data.get("explanation", "")
        )

        provider = settings.llm_provider.lower()

        if provider == "gemini" and not settings.gemini_api_key:
            msg = (
                "Gemini provider selected but GEMINI_API_KEY is not set. "
                "Set GEMINI_API_KEY in your .env to enable AI features."
            )
            logger.warning(msg)
            return (f"AI Unavailable: {msg}", "AI Unavailable")
        if provider == "openai" and not settings.openai_api_key:
            msg = (
                "OpenAI provider selected but OPENAI_API_KEY is not set. "
                "Set OPENAI_API_KEY in your .env to enable AI features."
            )
            logger.warning(msg)
            return (f"AI Unavailable: {msg}", "AI Unavailable")
        if provider in ("huggingface", "hf") and not settings.hf_api_key:
            msg = (
                "Hugging Face provider selected but HF_API_KEY is not set. "
                "Set HF_API_KEY in your .env to enable AI features."
            )
            logger.warning(msg)
            return (f"AI Unavailable: {msg}", "AI Unavailable")
        if provider == "groq" and not settings.groq_api_key:
            msg = (
                "Groq provider selected but GROQ_API_KEY is not set. "
                "Set GROQ_API_KEY in your .env to enable AI features."
            )
            logger.warning(msg)
            return (f"AI Unavailable: {msg}", "AI Unavailable")

        last_exception = None

        def parse_llm_response(text: str) -> tuple[str, str]:
            parts = text.split("```")
            if len(parts) >= 3:
                explanation = parts[0].strip()
                solution = "```" + parts[1] + "```"
                return solution, explanation
            return text, "Explanation could not be separated from the code."

        async def call_huggingface() -> tuple[str, str]:
            model = settings.hf_model_name or settings.llm_model_name
            url = f"https://api-inference.huggingface.co/models/{model}"
            headers = {"Authorization": f"Bearer {settings.hf_api_key}"}
            attempt = 0
            while attempt < 3:
                attempt += 1
                logger.info(f"Hugging Face attempt {attempt}: POST {url}")
                try:
                    async with httpx.AsyncClient(timeout=30.0) as client:
                        payload = {"inputs": formatted_prompt}
                        resp = await client.post(url, headers=headers, json=payload)
                        resp.raise_for_status()
                        data = resp.json()
                        if isinstance(data, dict):
                            content = data.get("generated_text") or data.get("text") or str(data)
                        elif isinstance(data, list) and data and isinstance(data[0], dict):
                            content = data[0].get("generated_text") or data[0].get("text") or str(data)
                        else:
                            content = str(data)
                        return parse_llm_response(content)
                except Exception as exc:
                    logger.warning(f"Hugging Face request attempt {attempt} failed: {exc}")
                    if attempt >= 3:
                        logger.error("Hugging Face request failed after 3 attempts", exc_info=exc)
                        raise
                    await asyncio.sleep(0.5 * attempt)

        async def call_openai() -> tuple[str, str]:
            from langchain_openai import ChatOpenAI
            client = ChatOpenAI(
                model=settings.openai_model_name or settings.llm_model_name,
                openai_api_key=settings.openai_api_key,
                temperature=0.1,
            )
            response = await client.ainvoke(formatted_prompt)
            content = getattr(response, "content", str(response))
            return parse_llm_response(content)

        async def call_gemini() -> tuple[str, str]:
            from langchain_google_genai import ChatGoogleGenerativeAI
            client = ChatGoogleGenerativeAI(
                model=settings.gemini_model_name or settings.llm_model_name,
                google_api_key=settings.gemini_api_key,
                temperature=0.1,
            )
            response = await client.ainvoke(formatted_prompt)
            content = getattr(response, "content", str(response))
            return parse_llm_response(content)

        async def call_groq() -> tuple[str, str]:
            from langchain_groq import ChatGroq
            client = ChatGroq(
                model=settings.groq_model_name or settings.llm_model_name,
                groq_api_key=settings.groq_api_key,
                temperature=0.1,
            )
            response = await client.ainvoke(formatted_prompt)
            content = getattr(response, "content", str(response))
            return parse_llm_response(content)

        try:
            logger.info(f"Generating solution via provider: {provider}")
            if provider in ("huggingface", "hf"):
                return await call_huggingface()
            if provider == "openai":
                return await call_openai()
            if provider == "gemini":
                return await call_gemini()
            if provider == "groq":
                return await call_groq()
            if provider == "none":
                return "AI Unavailable", "AI features are disabled (LLM_PROVIDER=none)."
            raise ValueError(f"Unknown LLM provider: {provider}")
        except Exception as exc:
            last_exception = exc
            logger.exception("LLM invocation failed")
            hint = (
                "LLM call failed. Check your API key and network. "
                "Alternatively, set LLM_PROVIDER=none to disable AI features."
            )
            fallback_explanation = (
                "AI Unavailable: An error occurred while calling the LLM.\n"
                f"Provider: {provider}\n"
                f"Error: {str(exc)}\n\n{hint}"
            )
            return "AI Unavailable", fallback_explanation

llm_service = LLMService()
