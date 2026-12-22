from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([("system", "You are a good teacher."),
("human", "write an explanation for {topic} written in {level} language")])