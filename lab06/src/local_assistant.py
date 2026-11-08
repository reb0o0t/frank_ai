from experiments import call
while True:
    text=input('Учебное событие или пустая строка для выхода: ')
    if not text:break
    result=call('lab-qwen',text,system='Ты локальный аналитик ИБ. Отделяй факты от гипотез. Не выдумывай недостающие сведения.',max_tokens=220)
    print(result['answer'] or result.get('error'))
