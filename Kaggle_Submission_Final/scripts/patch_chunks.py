import os
import glob

files = glob.glob("/Users/oli/Documents/Oli Works/arc_epistemic/Kaggle_Submission_Final/2_Notebook/Kaggle_Chunks/*.py")
files.append("/Users/oli/Documents/Oli Works/arc_epistemic/Kaggle_Submission_Final/2_Notebook/kaggle_public_demo.py")

for file in files:
    with open(file, 'r') as f:
        content = f.read()

    # Fix 1: Ollama isolated SQLite Models dir to prevent locking crashes
    content = content.replace(
        '# Server A on GPU 0\n    os.system("CUDA_VISIBLE_DEVICES=0 OLLAMA_HOST=127.0.0.1:11434 ollama serve > /dev/null 2>&1 &")\n    # Server B on GPU 1\n    os.system("CUDA_VISIBLE_DEVICES=1 OLLAMA_HOST=127.0.0.1:11435 ollama serve > /dev/null 2>&1 &")',
        'os.system("mkdir -p /kaggle/working/ollama_0 /kaggle/working/ollama_1")\n    # Server A on GPU 0\n    os.system("CUDA_VISIBLE_DEVICES=0 OLLAMA_MODELS=/kaggle/working/ollama_0 OLLAMA_HOST=127.0.0.1:11434 ollama serve > /dev/null 2>&1 &")\n    # Server B on GPU 1\n    os.system("CUDA_VISIBLE_DEVICES=1 OLLAMA_MODELS=/kaggle/working/ollama_1 OLLAMA_HOST=127.0.0.1:11435 ollama serve > /dev/null 2>&1 &")'
    )

    # Fix 2: Ollama model creation and pre-loading
    content = content.replace(
        'os.system("OLLAMA_HOST=127.0.0.1:11434 ollama create opus -f /kaggle/working/Modelfile > /dev/null 2>&1")\n    os.system("OLLAMA_HOST=127.0.0.1:11435 ollama create opus -f /kaggle/working/Modelfile > /dev/null 2>&1")',
        'os.system("OLLAMA_MODELS=/kaggle/working/ollama_0 OLLAMA_HOST=127.0.0.1:11434 ollama create opus -f /kaggle/working/Modelfile > /dev/null 2>&1")\n    os.system("OLLAMA_MODELS=/kaggle/working/ollama_1 OLLAMA_HOST=127.0.0.1:11435 ollama create opus -f /kaggle/working/Modelfile > /dev/null 2>&1")\n    # Pre-load into GPU VRAM\n    os.system("OLLAMA_MODELS=/kaggle/working/ollama_0 OLLAMA_HOST=127.0.0.1:11434 ollama run opus \'\' > /dev/null 2>&1")\n    os.system("OLLAMA_MODELS=/kaggle/working/ollama_1 OLLAMA_HOST=127.0.0.1:11435 ollama run opus \'\' > /dev/null 2>&1")'
    )

    # Fix 3: Loop Enumeration to fix offset Pandas DataFrame output bug
    content = content.replace(
        'for idx, row in df.iterrows():',
        'for i, (idx, row) in enumerate(df.iterrows()):'
    )
    content = content.replace(
        'print(f"\\n\\U0001f9e0 [{idx+1}/{len(df)}] Evaluating Task: {task_id} ({row[\'family\'][:15]})", flush=True)',
        'print(f"\\n\\U0001f9e0 [{i+1}/{len(df)}] Evaluating Task: {task_id} ({row[\'family\'][:15]})", flush=True)'
    )

    with open(file, 'w') as f:
        f.write(content)
