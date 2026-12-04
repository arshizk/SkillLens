Colab notebooks. Upload to colab.research.google.com and use a T4 GPU runtime.
- `train_bert_colab.ipynb`: fine-tunes BERT / JobSpanBERT on SkillSpan and scores dev spans (B1, M1).
- `skills_on_usajobs_colab.ipynb`: trains the chosen model, extracts skills from every USAJOBS posting and links them to ESCO.
- `llm_fewshot_colab.ipynb`: few-shot open LLM (Qwen2.5-Instruct) on SkillSpan dev with the same span scoring (M2).
- `final_evaluation_colab.ipynb`: final scores of all models on SkillSpan test and our 200 labelled USAJOBS sentences (no uploads needed).
