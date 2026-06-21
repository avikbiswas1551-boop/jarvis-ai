from dotenv import load_dotenv
from mem0 import MemoryClient
import logging
import json

load_dotenv()
user_name = 'David'
mem0 = MemoryClient()

def process_conversation(conversation):
    important_strings = []
    for message in conversation:
        if message["role"] == "user":
            important_strings.append(message["content"])
    return important_strings

def add_memory(conversation):
    important_strings = process_conversation(conversation)
    for string in important_strings:
        mem0.add([{"role": "user", "content": string}], user_id="David")

def get_memory_by_query():
    query = f"What are {user_name}'s preferences?"
    results = mem0.search(query, user_id=user_name)
    memories = [{"memory": result["memory"], "updated_at": result["updated_at"]} for result in results]
    memories_str = json.dumps(memories)
    print(f"Memories: {memories_str}")
    return memories_str

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    conversation = [
        {"role": "user", "content": "I really like Arijit Singh."},
        {"role": "assistant", "content": "That is a good choice."},
        {"role": "user", "content": "I think so too."},
        {"role": "assistant", "content": "What is your favorite song by them?"},
        {"role": "user", "content": "I'm just chatting with you."},
    ]
    add_memory(conversation)
    get_memory_by_query()

