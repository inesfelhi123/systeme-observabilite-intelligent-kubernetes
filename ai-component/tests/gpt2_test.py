from transformers import GPT2LMHeadModel, GPT2Tokenizer
import torch
import json

# Charger modèle et tokenizer
model_name = "gpt2"
tokenizer = GPT2Tokenizer.from_pretrained(model_name)
model = GPT2LMHeadModel.from_pretrained(model_name)

# Charger log d’exemple
with open("logs/exemple_logs.json", "r") as f:
    log = json.load(f)

# Charger template prompt
with open("prompts/prompt_log.txt", "r", encoding="utf-8") as f:
    prompt_template = f.read()

# Remplacer placeholders {service}, {timestamp}, etc.
prompt = prompt_template.format(
    service=log["service"],
    timestamp=log["timestamp"],
    level=log["level"],
    trace_id=log["trace_id"],
    summary=log["annotations"]["summary"],
    description=log["annotations"]["description"],
    error_code=log["annotations"]["error_code"]
)

print("===== PROMPT ENVOYÉ =====")
print(prompt)

# Encodage du prompt
inputs = tokenizer.encode(prompt, return_tensors="pt")

# Génération
outputs = model.generate(
    inputs,
    max_length=300,     # longueur max
    num_return_sequences=1,
    temperature=0.7,    # créativité
    top_p=0.9,          # nucleus sampling
    do_sample=True
)

# Décodage
result = tokenizer.decode(outputs[0], skip_special_tokens=True)

print("\n===== RÉSULTAT GPT-2 =====")
print(result)
