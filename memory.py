def add_message(messages, role, content):

    messages.append({
        "role": role,
        "content": content
    })

    return messages