import json
import os

from openai import OpenAI

openai = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "set_price",
            "description": "Установить цену за один кусок пиццы",
            "parameters": {
                "type": "object",
                "properties": {
                    "price": {
                        "type": "integer",
                        "description": "Цена за один кусок пиццы в рублях"
                    }
                },
                "required": ["price"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_pieces",
            "description": "Установить количество съеденных кусков пиццы для конкретного человека",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Имя человека"
                    },
                    "count": {
                        "type": "integer",
                        "description": "Количество съеденных кусков"
                    }
                },
                "required": ["name", "count"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_total",
            "description": "Получить общую сумму для всех или для конкретного человека",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Имя человека (опционально, если не указано - показать всех)"
                    }
                },
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "end_session",
            "description": "Завершить сессию, когда пицца кончилась",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    }
]

SYSTEM_PROMPT = """Ты ведёшь учёт съеденной пиццы для компании людей.

Твоя задача:
1. Сначала узнать цену одного куска пиццы (вызвать set_price)
2. Записывать количество съеденных кусков для каждого человека (вызвать set_pieces с именем и количеством)
3. По запросу показывать сколько должен конкретный человек или все (вызвать get_total)
4. Когда пицца кончилась - завершить сессию (вызвать end_session)

Всегда отвечай на русском языке, кратко и по делу."""


def plural_pieces(count: int) -> str:
    """Возвращает правильное склонение слова 'кусок'"""
    if count % 10 == 1 and count % 100 != 11:
        return "кусок"
    elif count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return "куска"
    else:
        return "кусков"


def handler(event, context):
    session = event.get("session", {})
    session_state = event.get("state", {}).get("session", {})
    request_text = event.get("request", {}).get("original_utterance", "")
    
    price_per_piece = session_state.get("price_per_piece")
    people = session_state.get("people", {})
    
    people_info = ", ".join([f"{name}: {count}" for name, count in people.items()]) if people else "никто не ел"
    
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": f"Текущее состояние: цена={price_per_piece}, съели: {people_info}"},
        {"role": "user", "content": request_text}
    ]
    
    response = openai.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "google/gemini-2.5-flash"),
        messages=messages,
        tools=TOOLS,
        tool_choice="auto"
    )
    
    message = response.choices[0].message
    new_session_state = session_state.copy()
    if "people" not in new_session_state:
        new_session_state["people"] = {}
    end_session = False
    response_text = ""
    
    if message.tool_calls:
        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            
            if function_name == "set_price":
                new_session_state["price_per_piece"] = arguments["price"]
                new_session_state["people"] = {}
                response_text = f"Отлично! Кусок пиццы стоит {arguments['price']} рублей. Говорите, кто съел кусок."
            
            elif function_name == "set_pieces":
                name = arguments["name"]
                count = arguments["count"]
                new_session_state["people"][name] = count
                response_text = f"Записано! {name} съел {count} {plural_pieces(count)}."
            
            elif function_name == "get_total":
                price = new_session_state.get("price_per_piece", 0)
                people = new_session_state.get("people", {})
                
                if "name" in arguments and arguments["name"]:
                    name = arguments["name"]
                    count = people.get(name, 0)
                    total = price * count
                    response_text = f"{name} съел {count} {plural_pieces(count)} по {price} рублей. Должен: {total} рублей."
                else:
                    if not people:
                        response_text = "Никто ещё не ел пиццу."
                    else:
                        lines = []
                        grand_total = 0
                        for name, count in people.items():
                            total = price * count
                            lines.append(f"{name}: {count} {plural_pieces(count)} = {total} руб.")
                            grand_total += total
                        response_text = "\n".join(lines) + f"\nОбщий итог: {grand_total} рублей."
            
            elif function_name == "end_session":
                price = new_session_state.get("price_per_piece", 0)
                people = new_session_state.get("people", {})
                
                if not people:
                    response_text = "Пицца кончилась! До встречи!"
                else:
                    lines = []
                    grand_total = 0
                    for name, count in people.items():
                        total = price * count
                        lines.append(f"{name}: {count} {plural_pieces(count)} = {total} руб.")
                        grand_total += total
                    response_text = "\n".join(lines) + f"\nИтого: {grand_total} рублей. До встречи!"
                
                end_session = True
                new_session_state = {}
    
    if not response_text and message.content:
        response_text = message.content
    
    if not response_text:
        response_text = "Привет! Скажите, сколько стоит один кусок пиццы?"
    
    return {
        "version": event["version"],
        "session_state": new_session_state,
        "response": {
            "text": response_text,
            "end_session": end_session
        }
    }
