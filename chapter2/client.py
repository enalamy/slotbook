import httpx, json, logging

from pathlib import Path

script_dir = Path(__file__).resolve().parent
project_dir = script_dir.parent
export_dir = project_dir / "exports"

export_dir.mkdir(parents=True, exist_ok=True)
log_path = export_dir / "http_client.log"
result_path = export_dir / "http_result.json"

logging.basicConfig(
    filename=log_path,
    encoding="utf-8",
    format="%(asctime)s %(message)s",
)
data = {}
urls = {
    "rooms": "http://127.0.0.1:8000/rooms.json",
    "slots": "http://127.0.0.1:8000/slots.json",
}

with httpx.Client(timeout=5.0) as client:

    for key, url in urls.items():
        try:
            response = client.get(url)
            response.raise_for_status()
            obj = response.json()

            if isinstance(obj, list):
                data[key] = obj
            else:
                logging.error("URL: %s | %s: ожидался список", response.url, key)
        except httpx.RequestError as exc:
            logging.error("Ошибка запроса к %s: %s", exc.request.url, exc)
        except httpx.HTTPStatusError as exc:
            logging.error("HTTP: %s | URL: %s", exc.response.status_code, exc.request.url)
        except json.JSONDecodeError as exc:
            logging.error("Невозможно декодировать JSON | URL: %s | Причина: %s", response.url, exc)

if len(data) > 0:
    with open(result_path, "w", encoding = "utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
    if len(data) == 1:
        print("Успешно: 1 из 2. Сохранена часть данных.")
    if len(data) == 2:
        print("Успешно: 2 из 2")
else:
    print("Успешно: 0 из 2. Файл результата не обновлён.")
            