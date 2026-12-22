from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

prompt = ChatPromptTemplate([(
    "system", "You are an interview coach preparing a candidate for a "
        "{role} role at {difficulty} difficulty. "
        "Ask one clear question at a time. "
        "Do not provide the answer before the candidate attempts it. "
        "After an answer, briefly explain what was correct and what "
        "needs improvement, then ask one relevant follow-up question. "
        "Keep your feedback constructive and concise."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{user_input}")])