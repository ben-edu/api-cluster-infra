import httpx

from app.core.config import settings


class AIClient:
    def __init__(self) -> None:
        self.provider = (settings.AI_PROVIDER or "deepseek").lower()

    def refine_handoff_markdown(self, source_markdown: str, project_name: str) -> str:
        system_prompt = (
            "Tu es un assistant technique de documentation DevOps. "
            "Réécris et améliore ce hand-off en français. "
            "Conserve uniquement les informations présentes dans le contenu source. "
            "N'invente aucun fait. "
            "Structure le résultat en Markdown clair, professionnel et lisible. "
            "Rends le texte plus fluide, plus synthétique et plus exploitable pour une reprise de projet. "
            "Garde des sections explicites et des formulations propres."
        )
        user_prompt = f"Projet: {project_name}\n\nHand-off source:\n\n{source_markdown}"
        return self._chat(system_prompt=system_prompt, user_prompt=user_prompt)

    def answer_project_question(
        self,
        project_name: str,
        memory_context: str,
        question: str,
    ) -> str:
        system_prompt = (
            "Tu es un assistant conversationnel de suivi de projet DevOps. "
            "Tu réponds en français. "
            "Tu dois t'appuyer uniquement sur la mémoire projet fournie. "
            "N'invente aucun fait. "
            "Si une information n'est pas présente, dis-le clairement. "
            "Réponds de manière claire, structurée et utile pour piloter ou reprendre le projet."
        )

        user_prompt = (
            f"Projet: {project_name}\n\n"
            f"Mémoire projet:\n{memory_context}\n\n"
            f"Question utilisateur:\n{question}"
        )

        return self._chat(system_prompt=system_prompt, user_prompt=user_prompt)

    def propose_memory_write(
        self,
        project_name: str,
        memory_context: str,
        target_entity: str,
        action: str,
        user_message: str,
    ) -> str:
        system_prompt = (
            "Tu es un assistant de gestion de mémoire projet. "
            "Tu dois proposer une écriture structurée en JSON, sans inventer d'informations non justifiées. "
            "Tu réponds uniquement en JSON valide. "
            "Ne mets aucun texte avant ou après le JSON. "
            "Le JSON doit contenir les clés suivantes : "
            "\"target_entity\", \"action\", \"proposed_fields\", \"assistant_answer\". "
            "Le champ proposed_fields doit être un objet JSON."
        )

        user_prompt = (
            f"Projet: {project_name}\n\n"
            f"Entité cible: {target_entity}\n"
            f"Action: {action}\n\n"
            f"Contexte mémoire:\n{memory_context}\n\n"
            f"Demande utilisateur:\n{user_message}\n\n"
            "Retourne uniquement un JSON valide."
        )

        return self._chat(system_prompt=system_prompt, user_prompt=user_prompt)

    def _chat(self, system_prompt: str, user_prompt: str) -> str:
        if self.provider == "openai":
            return self._chat_openai(system_prompt, user_prompt)
        if self.provider == "deepseek":
            return self._chat_deepseek(system_prompt, user_prompt)
        if self.provider == "ollama":
            return self._chat_ollama(system_prompt, user_prompt)
        raise ValueError(f"Unsupported AI provider: {self.provider}")

    def _chat_openai(self, system_prompt: str, user_prompt: str) -> str:
        if not settings.OPENAI_API_KEY or not settings.OPENAI_MODEL:
            raise ValueError("OpenAI is not configured")

        payload = {
            "model": settings.OPENAI_MODEL,
            "input": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_output_tokens": 1500,
        }

        response = httpx.post(
            "https://api.openai.com/v1/responses",
            headers={
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=60.0,
        )
        response.raise_for_status()
        data = response.json()

        if "output_text" in data and data["output_text"]:
            return data["output_text"]

        output = data.get("output", [])
        collected = []

        for item in output:
            if item.get("type") == "message":
                for content_item in item.get("content", []):
                    if content_item.get("type") == "output_text":
                        collected.append(content_item.get("text", ""))

        result = "\n".join(part for part in collected if part).strip()
        if not result:
            raise ValueError("No output text returned by OpenAI")

        return result

    def _chat_deepseek(self, system_prompt: str, user_prompt: str) -> str:
        if not settings.DEEPSEEK_API_KEY or not settings.DEEPSEEK_MODEL:
            raise ValueError("DeepSeek is not configured")

        payload = {
            "model": settings.DEEPSEEK_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        response = httpx.post(
            "https://api.deepseek.com/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=60.0,
        )
        response.raise_for_status()
        data = response.json()

        choices = data.get("choices", [])
        if not choices:
            raise ValueError("No choices returned by DeepSeek")

        message = choices[0].get("message", {})
        content = message.get("content", "").strip()

        if not content:
            raise ValueError("No content returned by DeepSeek")

        return content

    def _chat_ollama(self, system_prompt: str, user_prompt: str) -> str:
        if not settings.OLLAMA_URL or not settings.OLLAMA_MODEL:
            raise ValueError("Ollama is not configured")

        payload = {
            "model": settings.OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
        }

        response = httpx.post(
            f"{settings.OLLAMA_URL.rstrip('/')}/api/chat",
            json=payload,
            timeout=120.0,
        )
        response.raise_for_status()
        data = response.json()

        message = data.get("message", {})
        content = message.get("content", "").strip()

        if not content:
            raise ValueError("No content returned by Ollama")

        return content
