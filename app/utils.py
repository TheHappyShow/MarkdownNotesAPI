import language_tool_python as lt

def check_note(lang: str, note: str):
    if lang == 'ru':
        with lt.LanguageTool('ru-RU') as tool:
            matches = tool.check(note)
    elif lang == 'en':
        with lt.LanguageTool('en-US') as tool:
            matches = tool.check(note)
    else:
        return ['Incorrect tool']

    return [f"Сообщение: {m.message}" for m in matches]



