from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

class CodeSummarizer:
    def __init__(self):
        print("Loading CodeT5 model... (first time may take a few minutes)")
        self.tokenizer = AutoTokenizer.from_pretrained("Salesforce/codet5-base")
        self.model = AutoModelForSeq2SeqLM.from_pretrained("Salesforce/codet5-base")

    def summarize_code(self, code_snippet: str) -> str:
        """Summarize a code snippet"""
        inputs = self.tokenizer(code_snippet, return_tensors="pt", truncation=True, max_length=512)
        summary_ids = self.model.generate(inputs["input_ids"], max_length=64, num_beams=4)
        return self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
