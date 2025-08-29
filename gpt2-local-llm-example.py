# Simple AI text chat app using GPT-2 and Tkinter
# pip install transformers torch

import tkinter as tk
from typing import List
import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer
import csv

# Detect and use GPU if available, else fallback to CPU
device: torch.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

model_name: str = "gpt2-large"
# The below code will download the LLM's weights locally
# On Windows: C:\Users\%USERNAME%\.cache\huggingface\hub
# On Linux/macOS: ~/.cache/huggingface/hub
tokenizer: GPT2Tokenizer = GPT2Tokenizer.from_pretrained(model_name) # type: ignore
model: GPT2LMHeadModel = GPT2LMHeadModel.from_pretrained(model_name).to(device) # type: ignore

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
    conversation_history.append(f"You: {prompt}")
    full_prompt: str = "\n".join(conversation_history) + "\nAI:"
    inputs: torch.Tensor = tokenizer.encode(full_prompt, return_tensors="pt") # type: ignore
    inputs = inputs.to(device)
    pad_token_id = tokenizer.eos_token_id # type: ignore
    attention_mask: torch.Tensor = torch.ones(inputs.shape, dtype=torch.long).to(device)
    outputs: torch.Tensor = model.generate( # type: ignore
        inputs,
        attention_mask=attention_mask,
        max_length=inputs.shape[1] + 300,
        num_return_sequences=1,
        pad_token_id=pad_token_id,
        no_repeat_ngram_size=3,
        temperature=0.8,
        top_p=0.9
    ) # type: ignore
    response: str = tokenizer.decode(outputs[0], skip_special_tokens=True) # type: ignore
    reply: str = response.split("AI:")[-1].strip()
    conversation_history.append(f"AI: {reply}")
    return reply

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
root.title("Alpha AI")
root.configure(padx=10, pady=10)
root.minsize(400, 500)
btn_font: tuple[str, int] = ("Arial", 14)
root.option_add(str("*Font"), btn_font) # type: ignore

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
