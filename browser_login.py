from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import csv
import time
import re


PHONE = "996 116-39-94"

# 1. Стартовая страница входа соискателя
LOGIN_URL = "https://yoshkar-ola.hh.ru/account/login?role=applicant&backurl=%2F&hhtmFrom=main"

# 6. Настроенная страница поиска для твоего резюме
BASE_SEARCH_URL = (
    "https://yoshkar-ola.hh.ru/search/vacancy"
    "?resume=22df48daff104995510039ed1f7a686f614e47"
    "&from=resumelist&hhtmFromLabel=vacancies_for_resume_button&hhtmFrom=resume_list"
)


def is_suitable(card_text: str) -> bool:
    text = card_text.lower()

    # опыт: без опыта или 1–3 года
    if (
        "без опыта" not in text
        and "опыт 1-3 года" not in text
        and "опыт 1–3 года" not in text
    ):
        return False

    # формат/города
    is_remote = (
        "можно удалённо" in text
        or "удаленно" in text
        or "удалённо" in text
        or "удаленная работа" in text
    )

    in_yoshkar = "йошкар-ола" in text
    in_spb = "санкт-петербург" in text or "санкт петербург" in text

    # Йошкар-Ола и СПб разрешаем офис/гибрид
    if in_yoshkar or in_spb:
        pass
    else:
        # другие города только при удалёнке
        if not is_remote:
            return False

    # зарплата: если указана — не меньше 30k
    numbers = [int(n.replace(" ", "")) for n in re.findall(r"\d[\d ]{3,}", text)]
    if numbers and max(numbers) < 30000:
        return False

    return True


def login(driver, wait):
    # 1. Открываем страницу входа соискателя
    driver.get(LOGIN_URL)

    # 2. Нажимаем первую кнопку "Войти" (Я ищу работу)
    enter_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[.//span[contains(text(), 'Войти')]]")
        )
    )
    enter_button.click()

    # Дальше появляется форма с телефоном

    # 3. Вводим номер телефона (без первой 7, префикс +7 уже в компоненте)
    phone_input = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "input[data-qa='magritte-phone-input-national-number-input']")
        )
    )
    phone_input.clear()
    phone_input.send_keys("9961163994")  # твой номер без +7

    # 4. Нажимаем кнопку "Дальше"
    next_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[.//span[contains(text(), 'Дальше')]]")
        )
    )
    next_button.click()

    # 5. Ты сам вводишь код из СМС в браузере, вход завершится автоматически
    print("Введи код из СМС в браузере. Когда авторизация завершится и ты окажешься в личном кабинете, нажми Enter в консоли.")
    input("Нажми Enter здесь после успешного входа: ")

    # 6. Сразу переходим на твою настроенную страницу выдачи
    driver.get(BASE_SEARCH_URL)


def get_max_page(driver):
    """
    Определяем максимальный номер страницы по пагинации (data-qa='pager-page').
    """
    time.sleep(2)
    pager_links = driver.find_elements(By.XPATH, "//a[@data-qa='pager-page']")
    if not pager_links:
        return 0

    numbers = []
    for a in pager_links:
        try:
            n = int(a.text)
            numbers.append(n)
        except ValueError:
            pass

    if not numbers:
        return 0

    return max(numbers) - 1  # индексы: 0..max_page


def collect_vacancies_on_page(driver, wait, page_number: int):
    search_url = BASE_SEARCH_URL + f"&page={page_number}"
    driver.get(search_url)

    # ждём заголовок "Найдено ... подходящих вакансии для резюме"
    title_container = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "div[data-qa='title-container']")
        )
    )

    title_text = title_container.text  # "Найдено 922 подходящих вакансии для резюме"

    # при желании можно достать число
    match = re.search(r"Найдено\s+(\d+)\s+подходящих вакан", title_text)
    if match:
        total_on_page = int(match.group(1))
        print(f"На странице {page_number} в заголовке написано: {total_on_page} подходящих")
    else:
        print(f"Заголовок на странице {page_number}: {title_text}")

    vacancies = []

    cards = driver.find_elements(
        By.XPATH,
        "//div[.//a[contains(@href, '/vacancy/')]][.//*[contains(text(), 'Откликнуться')]]",
    )

    for card in cards:
        title_el = card.find_element(By.XPATH, ".//a[contains(@href, '/vacancy/')]")
        title = title_el.text
        url = title_el.get_attribute("href")

        try:
            company_el = card.find_element(
                By.XPATH, ".//a[contains(@href, '/employer/')]"
            )
            company = company_el.text
        except:
            company = ""

        text = card.text  # город, формат, опыт, зарплата, описание [page:332]

        if not is_suitable(text):
            continue

        vacancies.append(
            {
                "title": title,
                "url": url,
                "company": company,
                "raw_text": text,
                "page": page_number,
            }
        )

        time.sleep(0.5)

    return vacancies


def main():
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)
    wait = WebDriverWait(driver, 20)

    try:
        # шаги 1–5: вход по телефону, как ты описал
        login(driver, wait)

        # Мы уже на BASE_SEARCH_URL после login()
        max_page = get_max_page(driver)
        print(f"Страницы выдачи: от 0 до {max_page}")

        all_vacancies = []

        # 7. Обход всех страниц
        for page_idx in range(0, max_page + 1):
            print(f"\nСобираю подходящие вакансии на странице {page_idx}...")
            page_vacancies = collect_vacancies_on_page(driver, wait, page_idx)
            all_vacancies.extend(page_vacancies)
            print(f"На странице {page_idx} найдено подходящих: {len(page_vacancies)}")
            time.sleep(2)

        print(f"\nИТОГО подходящих вакансий: {len(all_vacancies)}\n")

        # после того, как all_vacancies заполнен
        unique = {}
        for v in all_vacancies:
            key = (v["title"], v["company"])
            # если такая пара уже была, пропускаем
            if key in unique:
                continue
            unique[key] = v

        unique_vacancies = list(unique.values())
        print(f"\nИТОГО уникальных вакансий: {len(unique_vacancies)}\n")
        for v in unique_vacancies:
            print(f"[стр. {v['page']}] {v['title']} | {v['company']} | {v['url']}")

        csv_filename = "vacancies.csv"
        with open(csv_filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["title", "company", "url", "page", "raw_text"],
            )
            writer.writeheader()
            for v in unique_vacancies:
                writer.writerow(v)

        print(f"\nCSV сохранён в файле: {csv_filename}")

    finally:
        print("\nГотово. Браузер оставляю открытым, чтобы ты мог посмотреть результаты.")
        # driver.quit()


if __name__ == "__main__":
    main()