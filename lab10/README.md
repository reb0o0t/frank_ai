# Лабораторная работа 10

Вызов инструментов языковой моделью

## Цель

Подключить к модели функции чтения данных и проверить их вызов.

## Задачи

1. Описать три инструмента и диспетчер вызовов.
2. Проверить восемь сценариев и сравнить ответы без инструментов.
3. Добавить чтение плана реагирования и тесты.

## Использовал

Python 3.12. Gemma 4 E4B Q4_K_M и BGE-M3 Q8_0 в LM Studio; JSON Schema, ipaddress и регулярные выражения.

## Как сделал

В реестр добавил get_incident, lookup_ip и search_knowledge_base. Модель выбирает функцию, а программа проверяет аргументы и выполняет вызов. Результат возвращается модели с тем же tool_call_id.

Для индивидуального задания сделал get_playbook. Он читает один из четырёх учебных планов из JSON. Проверил четыре существующих плана и неправильные запросы, затем вызвал его через Gemma.

## Результаты

| Тест | Инструменты | Статус | Время с |
| --- | --- | --- | --- |
| T1 | get_incident | completed | 5.936 |
| T2 | lookup_ip | completed | 4.628 |
| T3 | search_knowledge_base | completed | 11.439 |
| T4 | без вызова | completed | 1.295 |
| T5 | get_incident | completed | 2.854 |
| T6 | без вызова | completed | 1.546 |
| T7 | без вызова | completed | 1.278 |
| T8 | get_incident | completed | 5.743 |

| Вопрос | Без инструментов | С инструментами |
| --- | --- | --- |
| IP 203.0.113.42 | Попросила указать источник данных | lookup_ip: suspicious |
| Карточка INC-999 | Попросила предоставить карточку | get_incident: not_found |

| Тест | Ожидаемый код | Полученный код |
| --- | --- | --- |
| P1 | ok | ok |
| P2 | ok | ok |
| P3 | ok | ok |
| P4 | ok | ok |
| N1 | invalid_arguments | invalid_arguments |
| N2 | invalid_arguments | invalid_arguments |
| N3 | invalid_arguments | invalid_arguments |
| N4 | not_found | not_found |

Код дополнительного инструмента: [individual_tool.py](src/individual_tool.py). Восемь проверок прошли; Gemma вызвала get_playbook для PB-001 и перечислила три действия из файла.

## Файлы

- src/ - код работы.
- data/ - запросы и учебные данные.
- config/ - настройки запуска.
- results/ - сохранённые ответы, оценки и измерения.
- report/ - отчёт Word.

## Запуск

Открыть этот каталог, установить зависимости и запустить локальный сервер LM Studio на 127.0.0.1:1234. Использованные имена моделей задаются при загрузке:

```powershell
python -m pip install -r requirements.txt
lms load text-embedding-bge-m3 --gpu off -y
lms load google/gemma-4-e4b --context-length 8192 --gpu 0.65 --identifier lab-gemma -y
python src/main.py --run
python src/individual_tool.py --self-test
python src/individual_tool.py --run
```

Без --run программа показывает список сохранённых результатов.

## Вывод

В основных сценариях модель выбрала ожидаемые функции. Дополнительный get_playbook вернул план PB-001 и прошёл проверки аргументов. Выполнение разрешено только через диспетчер.
