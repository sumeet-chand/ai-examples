# Simple AI chat app using OpenAI API (GPT-4/5) and Tkinter
# pip install openai

import tkinter as tk
from typing import List, Tuple, Dict, Any
import openai
import csv

# Set your OpenAI API key here
openai.api_key = "YOUR_OPENAI_API_KEY"

def load_facts_from_csv(csv_path: str) -> List[str]:
    facts: List[str] = []
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            if len(row) == 2:
                facts.append(f"AI: {row[0]}: {row[1]}")
            else:
                facts.append(f"AI: {' '.join(row)}")
    return facts

conversation_history: List[str] = load_facts_from_csv("facts.csv")

def generate_response(prompt: str) -> str:
    conversation_history.append(f"User: {prompt}")
    
    messages: List[Dict[str, str]] = []
    for line in conversation_history:
        if line.startswith("System:"):
            messages.append({"role": "system", "content": line.replace("System:", "").strip()})
        elif line.startswith("User:"):
            messages.append({"role": "user", "content": line.replace("User:", "").strip()})
        elif line.startswith("AI:"):
            messages.append({"role": "assistant", "content": line.replace("AI:", "").strip()})
    response: Any = openai.ChatCompletion.create( # type: ignore
        model="gpt-4o",  # Use "gpt-4o" or "gpt-4" or "gpt-3.5-turbo" or "gpt-5" if available
        messages=messages,
        max_tokens=300,
        temperature=0.8,
        top_p=0.9
    )
    reply: str = response.choices[0].message.content.strip() # type: ignore
    conversation_history.append(f"AI: {reply}")
    return reply # type: ignore

def chat() -> None:
    prompt: str = entry.get()
    if not prompt.strip():
        return
    response: str = generate_response(prompt)
    chat_box.config(state=tk.NORMAL)
    chat_box.insert(tk.END, f"You: {prompt}\nAI: {response}\n\n")
    chat_box.config(state=tk.DISABLED)
    entry.delete(0, tk.END)

root: tk.Tk = tk.Tk()
root.title("Alpha AI (OpenAI API)")
root.configure(padx=10, pady=10)
root.minsize(400, 500)
btn_font: Tuple[str, int] = ("Arial", 14)
root.option_add("*Font", btn_font) # type: ignore

chat_box: tk.Text = tk.Text(root, width=50, height=20, state=tk.DISABLED)
chat_box.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

entry: tk.Entry = tk.Entry(root, width=40)
entry.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
entry.bind("<Return>", lambda event: chat())

send_button: tk.Button = tk.Button(root, text="Send", command=chat)
send_button.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")

root.grid_columnconfigure(0, weight=1)
root.grid_columnconfigure(1, weight=0)
root.grid_rowconfigure(0, weight=1)
root.grid_rowconfigure(1, weight=0)

root.mainloop()