# ollama_client.py
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "gemma3"  # или другой модель, которую ты используешь

def generate_cover_letter(resume_code: str, vacancy_text: str) -> str:
    if resume_code == "manual_1076":
        system_prompt = (
            "Ты помощник, который пишет краткие (5–7 предложений) "
            "сопроводительные письма для начинающего Manual QA. "
            "Не придумывай несуществующий опыт, пиши по делу, на русском."
        )
        profile = (
            "Мой профиль: начинающий инженер по тестированию, опыт ручного "
            "тестирования веб-приложений, DevTools, тест-кейсы и чек-листы, "
            "тест-анализ требований, базовый SQL, Postman, практика автотестов "
            "на Python (PyTest, Selenium, Page Object, Allure)."
        )
    else:
        system_prompt = (
            "Ты помощник, который пишет краткие (5–7 предложений) "
            "сопроводительные письма для начинающего QA/аналитика. "
            "Не придумывай несуществующий опыт, пиши по делу, на русском."
        )
        profile = (
            "Мой профиль: QA + аналитика, опыт чтения и уточнения ТЗ, описания "
            "пользовательских сценариев и бизнес-процессов, анализа требований, "
            "тестирования веб-приложений и API, базовый SQL, Python."
        )

    user_prompt = (
        f"{profile}\n\n"
        f"Текст вакансии:\n{vacancy_text}\n\n"
        "Сгенерируй сопроводительное письмо так, чтобы было понятно, "
        "как мой профиль подходит под эту вакансию."
    )

    data = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
    }

    resp = requests.post(OLLAMA_URL, json=data)
    resp.raise_for_status()
    out = resp.json()
    # в актуальной документации Ollama ответ чаще всего лежит в message.content[web:41][web:48][web:51]
    return out["message"]["content"]