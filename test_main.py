import json

from index import handler


def create_request(text: str, session_state: dict | None = None) -> dict:
    """Создает структуру запроса от Yandex Alice"""
    return {
        "version": "1.0",
        "session": {
            "session_id": "test-session-123",
            "message_id": 0,
            "user_id": "test-user-456"
        },
        "state": {
            "session": session_state or {}
        },
        "request": {
            "original_utterance": text,
            "command": text.lower(),
            "type": "SimpleUtterance"
        }
    }


def test_full_flow():
    """Тестирует полный флоу работы со скиллом"""
    print("=== Тест полного сценария ===\n")
    
    # 1. Первый запрос - приветствие
    print("1. Запрос без цены:")
    event = create_request("Привет")
    response = handler(event, None)
    print(f"   Ответ: {response['response']['text']}")
    print(f"   Session state: {response['session_state']}\n")
    
    # 2. Установка цены
    print("2. Установка цены 50 рублей:")
    event = create_request("50 рублей за кусок")
    response = handler(event, None)
    session_state = response['session_state']
    print(f"   Ответ: {response['response']['text']}")
    print(f"   Session state: {session_state}\n")
    
    # 3. Руслан съел 1 кусок
    print("3. Руслан съел 1 кусок:")
    event = create_request("Руслан съел 1 кусок", session_state)
    response = handler(event, None)
    session_state = response['session_state']
    print(f"   Ответ: {response['response']['text']}")
    print(f"   Session state: {session_state}\n")
    
    # 4. Алиса съела 2 куска
    print("4. Алиса съела 2 куска:")
    event = create_request("Алиса съела 2 куска", session_state)
    response = handler(event, None)
    session_state = response['session_state']
    print(f"   Ответ: {response['response']['text']}")
    print(f"   Session state: {session_state}\n")
    
    # 5. Данте съел 3 куска
    print("5. Данте съел 3 куска:")
    event = create_request("Данте съел 3 куска", session_state)
    response = handler(event, None)
    session_state = response['session_state']
    print(f"   Ответ: {response['response']['text']}")
    print(f"   Session state: {session_state}\n")
    
    # 6. Проверка долга Руслана
    print("6. Сколько Руслан должен:")
    event = create_request("Сколько Руслан должен?", session_state)
    response = handler(event, None)
    print(f"   Ответ: {response['response']['text']}\n")
    
    # 7. Проверка всех долгов
    print("7. Сколько все должны:")
    event = create_request("Сколько все должны?", session_state)
    response = handler(event, None)
    print(f"   Ответ: {response['response']['text']}\n")
    
    # 8. Завершение
    print("8. Пицца кончилась:")
    event = create_request("Пицца кончилась", session_state)
    response = handler(event, None)
    print(f"   Ответ: {response['response']['text']}")
    print(f"   End session: {response['response']['end_session']}")
    print(f"   Session state: {response['session_state']}\n")


def test_edge_cases():
    """Тестирует граничные случаи"""
    print("\n=== Тест граничных случаев ===\n")
    
    # Запрос баланса без установки цены
    print("1. Запрос баланса без цены:")
    event = create_request("Сколько я должен?")
    response = handler(event, None)
    print(f"   Ответ: {response['response']['text']}\n")
    
    # Попытка установить количество кусков без цены
    print("2. Установка кусков без цены:")
    event = create_request("Петя съел 5 кусков")
    response = handler(event, None)
    print(f"   Ответ: {response['response']['text']}\n")
    
    # Установка цены и сразу завершение
    print("3. Установка цены и сразу завершение:")
    event = create_request("100 рублей")
    response = handler(event, None)
    session_state = response['session_state']
    print(f"   Ответ: {response['response']['text']}")
    
    event = create_request("Пицца кончилась", session_state)
    response = handler(event, None)
    print(f"   Ответ: {response['response']['text']}\n")


def test_json_output():
    """Тестирует корректность JSON структуры ответа"""
    print("\n=== Тест структуры JSON ===\n")
    
    event = create_request("Привет")
    response = handler(event, None)
    
    # Проверяем обязательные поля
    assert "version" in response
    assert "session_state" in response
    assert "response" in response
    assert "text" in response["response"]
    assert "end_session" in response["response"]
    
    print("✓ Структура JSON корректна")
    print(f"Пример ответа:\n{json.dumps(response, ensure_ascii=False, indent=2)}\n")


if __name__ == "__main__":
    test_full_flow()
    test_edge_cases()
    test_json_output()
    print("✓ Все тесты завершены")

