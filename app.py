# -*- coding: utf-8 -*-
import os
import time
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from mock_data import MOCK_SAMPLES

# Global variables for models (loaded lazily for Live Mode)
llm = None
tokenizer = None
embedder = None
mnli_model = None
mnli_tokenizer = None

def get_local_model_path(model_name: str) -> str:
    """Finds the local cache directory snapshot for a Hugging Face model."""
    import os
    parts = model_name.split('/')
    if len(parts) == 2:
        folder_name = f"models--{parts[0]}--{parts[1]}"
    else:
        folder_name = f"models--{parts[0]}"
        
    cache_dir = os.path.expanduser("~/.cache/huggingface/hub")
    repo_path = os.path.join(cache_dir, folder_name)
    if not os.path.exists(repo_path):
        return model_name
        
    snapshots_path = os.path.join(repo_path, "snapshots")
    if not os.path.exists(snapshots_path):
        return model_name
        
    try:
        snapshots = os.listdir(snapshots_path)
        if not snapshots:
            return model_name
        return os.path.join(snapshots_path, snapshots[0])
    except Exception:
        return model_name


class CustomSentenceTransformer:
    def __init__(self, model_name, device):
        from transformers import AutoTokenizer, AutoModel
        import torch
        self.device = device
        local_path = get_local_model_path(model_name)
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(local_path, local_files_only=True)
            self.model = AutoModel.from_pretrained(local_path, local_files_only=True).to(device)
        except Exception:
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModel.from_pretrained(model_name).to(device)

    def encode(self, sentences, convert_to_numpy=True):
        import torch
        import torch.nn.functional as F
        encoded_input = self.tokenizer(sentences, padding=True, truncation=True, return_tensors='pt').to(self.device)
        with torch.no_grad():
            model_output = self.model(**encoded_input)
        token_embeddings = model_output[0]
        attention_mask = encoded_input['attention_mask']
        input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
        pooled = torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)
        normalized = F.normalize(pooled, p=2, dim=1)
        if convert_to_numpy:
            return normalized.cpu().numpy()
        return normalized


app = FastAPI(
    title="ECAD Web Dashboard Server",
    description="Backend API and static file server for Epistemic Conflict-Aware Drift Detection",
    version="1.0.0"
)

# Request model for analysis
class AnalysisRequest(BaseModel):
    question: str
    mode: str = "simulation"  # "simulation" or "live"
    temperature: float = 0.8

# Initialize static files directory if not exists
os.makedirs("static", exist_ok=True)

# Mount the static directory for CSS, JS, images
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def get_index():
    index_path = os.path.join("static", "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="index.html not found in static folder.")
    return FileResponse(index_path)

@app.get("/api/samples")
async def get_samples():
    """Retrieve lists of pre-calculated questions for the user to choose from."""
    samples = []
    for key, data in MOCK_SAMPLES.items():
        samples.append({
            "id": key,
            "question": data["question"],
            "answer": data["answer"]
        })
    return samples

@app.get("/api/sample/{sample_id}")
async def get_sample_data(sample_id: str):
    """Retrieve pre-calculated outputs for a specific sample."""
    if sample_id not in MOCK_SAMPLES:
        raise HTTPException(status_code=404, detail="Sample question not found.")
    return MOCK_SAMPLES[sample_id]

@app.post("/api/analyze")
async def analyze_question(request: AnalysisRequest):
    """Analyze a new question. If simulated, returns match or falls back to a template. If live, runs model."""
    q_clean = request.question.strip().lower()
    
    # 1. Simulation Mode
    if request.mode == "simulation":
        # Simulate network delay for a realistic analysis experience
        time.sleep(2.0)
        
        # Check if the question matches any of our pre-calculated ones
        for key, data in MOCK_SAMPLES.items():
            if data["question"].lower() in q_clean or q_clean in data["question"].lower():
                return data
                
        # If no match, generate a realistic-looking mock response for the custom question
        # This keeps the UI fully functional even for custom text inputs in simulation mode!
        import numpy as np
        import networkx as nx
        
        n_paths = 12
        sim_matrix = np.zeros((n_paths, n_paths))
        yes_indices = [0, 1, 3, 4, 6, 8, 9, 11]
        no_indices = [2, 5, 7, 10]
        
        for i in range(n_paths):
            for j in range(n_paths):
                if i == j:
                    sim_matrix[i, j] = 1.0
                elif i in yes_indices and j in yes_indices:
                    sim_matrix[i, j] = 0.70 + np.random.uniform(0, 0.22)
                elif i in no_indices and j in no_indices:
                    sim_matrix[i, j] = 0.50 + np.random.uniform(0, 0.30)
                else:
                    sim_matrix[i, j] = 0.10 + np.random.uniform(0, 0.25)
        sim_matrix = (sim_matrix + sim_matrix.T) / 2.0
        np.fill_diagonal(sim_matrix, 1.0)
        
        conf_matrix = np.zeros((n_paths, n_paths))
        for i in range(n_paths):
            for j in range(n_paths):
                if i == j:
                    conf_matrix[i, j] = 0.0
                elif (i in yes_indices and j in no_indices) or (i in no_indices and j in yes_indices):
                    conf_matrix[i, j] = 0.75 + np.random.uniform(0, 0.20)
                else:
                    conf_matrix[i, j] = 0.05 + np.random.uniform(0, 0.15)
        conf_matrix = (conf_matrix + conf_matrix.T) / 2.0
        np.fill_diagonal(conf_matrix, 0.0)
        
        # Build networkx graph
        G = nx.Graph()
        for i in range(n_paths):
            G.add_node(i)
        for i in range(n_paths):
            for j in range(i+1, n_paths):
                if sim_matrix[i, j] > 0.5:
                    G.add_edge(i, j, weight=float(sim_matrix[i, j]))
        
        pagerank_scores = nx.pagerank(G)
        anchor_idx = int(max(pagerank_scores, key=pagerank_scores.get))
        
        drift_scores = 1.0 - sim_matrix[anchor_idx]
        agreement_scores = sim_matrix.mean(axis=1)
        avg_conflict = conf_matrix.mean(axis=1)
        centrality_scores = np.array([pagerank_scores[i] for i in range(n_paths)])
        
        max_cent = centrality_scores.max() if centrality_scores.max() > 0 else 1.0
        centrality_norm = centrality_scores / max_cent
        energy_scores = 0.5 * avg_conflict + 0.3 * drift_scores - 0.2 * agreement_scores
        stability_scores = np.clip(
            0.35 * agreement_scores
            + 0.35 * sim_matrix[anchor_idx]
            + 0.30 * centrality_norm
            - 0.20 * avg_conflict,
            0.0, 1.0
        )
        
        cluster_labels = [0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0]
        
        paths = []
        for i in range(n_paths):
            ans_val = "Yes" if i in yes_indices else "No"
            paths.append(
                f"Reasoning:\n- step 1: Analyze the request: '{request.question}'\n"
                f"- step 2: This is path variant {i+1} at temperature {request.temperature}.\n"
                f"- step 3: Evaluation results point towards a final answer of {ans_val.lower()}.\n\n"
                f"Answer:\n{ans_val}"
            )
            
        return {
            "question": request.question,
            "answer": "yes",
            "paths": paths,
            "similarity_matrix": sim_matrix.tolist(),
            "conflict_matrix": conf_matrix.tolist(),
            "pagerank_scores": {str(k): float(v) for k, v in pagerank_scores.items()},
            "anchor_idx": anchor_idx,
            "drift_scores": drift_scores.tolist(),
            "energy_scores": energy_scores.tolist(),
            "stability_scores": stability_scores.tolist(),
            "cluster_labels": cluster_labels,
            "best_cluster": 0,
            "best_path_idx": 0,
            "best_path": paths[0],
            "conflict": float(avg_conflict.mean()),
            "drift": float(drift_scores.mean()),
            "energy": float(energy_scores.mean()),
            "stability": float(stability_scores.mean())
        }

    # 2. Live Model Mode (Dynamic PyTorch Imports)
    else:
        global llm, tokenizer, embedder, mnli_model, mnli_tokenizer
        try:
            import torch
            from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSequenceClassification
            import torch.nn.functional as F
            import networkx as nx
            import numpy as np
            from sklearn.cluster import SpectralClustering
            from sklearn.metrics.pairwise import cosine_similarity
            import re
            
            # Since local execution has CUDA=False, this will run on CPU
            device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            if device.type == "cpu":
                torch.set_num_threads(2)
                print("Optimized PyTorch CPU execution: set_num_threads(2)", flush=True)
            print(f"Initializing live models on device: {device}...")
            
            # Load tokenizer and models lazily (warning: will be slow on CPU)
            # Using Qwen2.5-0.5B-Instruct locally to prevent CPU Out-Of-Memory (OOM) crashes
            if llm is None or tokenizer is None:
                MODEL_NAME = "Qwen/Qwen2.5-0.5B-Instruct"
                local_model_path = get_local_model_path(MODEL_NAME)
                print(f"Loading LLM {MODEL_NAME} from resolved path {local_model_path}...")
                try:
                    tokenizer = AutoTokenizer.from_pretrained(local_model_path, local_files_only=True)
                    llm = AutoModelForCausalLM.from_pretrained(
                        local_model_path,
                        torch_dtype=torch.float32,
                        local_files_only=True
                    ).to(device)
                    print("LLM loaded from local cache successfully!")
                except Exception as e:
                    print(f"Local LLM load failed ({str(e)}). Retrying online...")
                    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
                    llm = AutoModelForCausalLM.from_pretrained(
                        MODEL_NAME,
                        torch_dtype=torch.float32
                    ).to(device)
                    print("LLM loaded online successfully!")
                
            if embedder is None:
                print("Loading Sentence-Embedder (using custom transformers fallback)...")
                embedder = CustomSentenceTransformer("sentence-transformers/all-mpnet-base-v2", device)
                print("Embedder loaded successfully!")
                
            if mnli_model is None or mnli_tokenizer is None:
                NLI_MODEL_NAME = "cross-encoder/nli-deberta-v3-xsmall"
                local_nli_path = get_local_model_path(NLI_MODEL_NAME)
                print(f"Loading NLI classifier {NLI_MODEL_NAME} from resolved path {local_nli_path}...")
                try:
                    mnli_tokenizer = AutoTokenizer.from_pretrained(local_nli_path, local_files_only=True)
                    mnli_model = AutoModelForSequenceClassification.from_pretrained(local_nli_path, local_files_only=True).to(device)
                    print("NLI classifier loaded from local cache successfully!")
                except Exception as e:
                    print(f"Local NLI load failed ({str(e)}). Retrying online...")
                    mnli_tokenizer = AutoTokenizer.from_pretrained(NLI_MODEL_NAME)
                    mnli_model = AutoModelForSequenceClassification.from_pretrained(NLI_MODEL_NAME).to(device)
                    print("NLI classifier loaded online successfully!")
                mnli_model.eval()
            
            # Helper functions from notebook
            def generate_prompt_variants(q):
                return [
                    q,
                    f"Think step by step and answer the question: {q}",
                    f"Carefully reason through the problem before answering: {q}",
                    f"Provide detailed reasoning followed by the final answer: {q}"
                ]
                
            system_prompt = (
                "You are a precise and extremely concise step-by-step reasoning assistant. For the given question, "
                "you must analyze it under 'Reasoning:' in 2-3 short bullet points, and then state the "
                "final answer as 'Answer:\nYes' or 'Answer:\nNo'. Keep it very brief.\n\n"
                "Example 1:\n"
                "Question: Would an Olympic athlete be tired out after running a single mile?\n"
                "Reasoning:\n"
                "- Olympic athletes are in peak condition and train for much longer distances.\n"
                "- A single mile is a standard warm-up for them.\n"
                "Answer:\n"
                "No\n\n"
                "Example 2:\n"
                "Question: Do fish need oxygen to survive?\n"
                "Reasoning:\n"
                "- Fish require oxygen for cellular respiration.\n"
                "- They extract dissolved oxygen from water using gills.\n"
                "Answer:\n"
                "Yes"
            )

            def generate_reasoning(prompt, temp=0.8):
                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
                text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
                text += "Reasoning:\n"
                model_inputs = tokenizer(text, return_tensors="pt").to(llm.device)
                
                with torch.no_grad():
                    outputs = llm.generate(
                        **model_inputs,
                        max_new_tokens=180,
                        do_sample=True,
                        temperature=temp,
                        top_p=0.95
                    )
                generated_ids = outputs[0][model_inputs.input_ids.shape[1]:]
                return "Reasoning:\n" + tokenizer.decode(generated_ids, skip_special_tokens=True)
                
            def contradiction_score(text1, text2):
                inputs = mnli_tokenizer(text1, text2, return_tensors="pt", truncation=True, max_length=512)
                inputs = {k: v.to(device) for k, v in inputs.items()}
                with torch.no_grad():
                    outputs = mnli_model(**inputs)
                    probs = F.softmax(outputs.logits, dim=-1)
                return probs[0, 0].item()  # Contradiction probability
                
            def build_conflict_matrix(paths_list):
                n = len(paths_list)
                c_mat = np.zeros((n, n))
                for i in range(n):
                    for j in range(i+1, n):
                        score = contradiction_score(paths_list[i], paths_list[j])
                        c_mat[i, j] = score
                        c_mat[j, i] = score
                return c_mat
                
            def build_graph(sim_mat):
                G_net = nx.Graph()
                n = len(sim_mat)
                for i in range(n):
                    G_net.add_node(i)
                for i in range(n):
                    for j in range(i+1, n):
                        if sim_mat[i, j] > 0.5:
                            G_net.add_edge(i, j, weight=float(sim_mat[i, j]))
                return G_net
                
            def extract_answer(text):
                text_lower = text.strip().lower()
                
                # 1. Standard pattern: "answer: yes" or "answer: no"
                match = re.search(r"answer\s*:\s*(yes|no)", text_lower)
                if match:
                    return match.group(1)
                    
                # Remove phrases like "yes or no" or "yes/no" because they don't indicate a verdict
                text_clean_phrases = re.sub(r"\b(yes\s+or\s+no|yes/no)\b", "", text_lower)
                
                # 2. Check if the text starts with yes or no
                clean_text = re.sub(r"^[^\w]+", "", text_clean_phrases)
                if clean_text.startswith("yes"):
                    if len(clean_text) == 3 or not clean_text[3].isalnum():
                        return "yes"
                if clean_text.startswith("no"):
                    if len(clean_text) == 2 or not clean_text[2].isalnum():
                        return "no"
                        
                # 3. Check if the text ends with yes or no
                clean_end = re.sub(r"[^\w]+$", "", text_clean_phrases)
                if clean_end.endswith("yes"):
                    if len(clean_end) == 3 or not clean_end[-4].isalnum():
                        return "yes"
                if clean_end.endswith("no"):
                    if len(clean_end) == 2 or not clean_end[-3].isalnum():
                        return "no"
                        
                # 4. Search for "the final answer is yes/no" or "final answer: yes/no"
                match = re.search(r"(?:final\s+answer|the\s+answer)\s*(?:is|:)\s*(yes|no)", text_clean_phrases)
                if match:
                    return match.group(1)
                    
                # 5. Last resort: count occurrences or find the last mentioned yes/no
                words = re.findall(r"\b(yes|no)\b", text_clean_phrases)
                if words:
                    yes_count = words.count("yes")
                    no_count = words.count("no")
                    if yes_count > no_count:
                        return "yes"
                    elif no_count > yes_count:
                        return "no"
                    else:
                        return words[-1]
                        
                return "unknown"
                
            # Pipeline execution
            prompts = generate_prompt_variants(request.question)
            temperatures = [0.8, 1.0, 1.2]
            paths = []
            
            # Generate 12 paths (4 prompts * 3 temperatures) to optimize execution speed on CPU
            print("Generating 12 reasoning paths (4 prompt variants * 3 temperatures)...", flush=True)
            path_idx = 0
            for i, p in enumerate(prompts):
                for t in temperatures:
                    path_idx += 1
                    print(f"  -> Generating path {path_idx}/12 (prompt variant {i+1}, temp={t})...", flush=True)
                    path = generate_reasoning(p, temp=t)
                    paths.append(path)
            print("All 12 reasoning paths generated successfully!", flush=True)
                    
            # Embeddings
            print("Computing sentence embeddings for all paths...", flush=True)
            embeddings = embedder.encode(paths, convert_to_numpy=True)
            similarity_matrix = cosine_similarity(embeddings)
            # Clip similarities to [0.0, 1.0] to prevent negative degrees in SpectralClustering normalized Laplacian
            similarity_matrix = np.clip(similarity_matrix, 0.0, 1.0)
            print("Similarity matrix computed!", flush=True)
            
            # Conflict matrix (BART-MNLI / Deberta NLI)
            # Since n = 6, comparison is 15 pairs
            print("Computing conflict matrix (comparing all 15 pairs of paths for contradiction)...", flush=True)
            conflict_matrix = build_conflict_matrix(paths)
            print("Conflict matrix computed!", flush=True)
            
            # Graph build and PageRank
            G = build_graph(similarity_matrix)
            pagerank_scores = nx.pagerank(G)
            
            anchor_idx = max(pagerank_scores, key=pagerank_scores.get)
            anchor_similarity = similarity_matrix[anchor_idx]
            drift_scores = 1.0 - anchor_similarity
            agreement_scores = similarity_matrix.mean(axis=1)
            avg_conflict = conflict_matrix.mean(axis=1)
            centrality_scores = np.array([pagerank_scores[i] for i in range(len(paths))])
            
            max_cent = centrality_scores.max() if centrality_scores.max() > 0 else 1.0
            centrality_norm = centrality_scores / max_cent
            
            energy_scores = (
                0.5 * avg_conflict
                + 0.3 * drift_scores
                - 0.2 * agreement_scores
            )
            
            stability_scores = np.clip(
                0.35 * agreement_scores
                + 0.35 * anchor_similarity
                + 0.30 * centrality_norm
                - 0.20 * avg_conflict,
                0.0, 1.0
            )
            
            # Spectral Clustering (2 clusters for 6 paths, 3 clusters for 12 paths)
            n_clusters = 2 if len(paths) <= 6 else 3
            spectral = SpectralClustering(n_clusters=n_clusters, affinity="precomputed", random_state=42)
            cluster_labels = spectral.fit_predict(similarity_matrix)
            
            cluster_stability = {}
            for cid in np.unique(cluster_labels):
                idx = np.where(cluster_labels == cid)[0]
                cluster_stability[cid] = np.mean(stability_scores[idx])
                
            best_cluster = max(cluster_stability, key=cluster_stability.get)
            cluster_indices = np.where(cluster_labels == best_cluster)[0]
            best_path_idx = cluster_indices[np.argmax(stability_scores[cluster_indices])]
            best_path = paths[best_path_idx]
            
            final_answer = extract_answer(best_path)
            
            return {
                "question": request.question,
                "answer": final_answer,
                "paths": paths,
                "similarity_matrix": similarity_matrix.tolist(),
                "conflict_matrix": conflict_matrix.tolist(),
                "pagerank_scores": {str(k): float(v) for k, v in pagerank_scores.items()},
                "anchor_idx": int(anchor_idx),
                "drift_scores": drift_scores.tolist(),
                "energy_scores": energy_scores.tolist(),
                "stability_scores": stability_scores.tolist(),
                "cluster_labels": cluster_labels.tolist(),
                "best_cluster": int(best_cluster),
                "best_path_idx": int(best_path_idx),
                "best_path": best_path,
                "conflict": float(avg_conflict.mean()),
                "drift": float(drift_scores.mean()),
                "energy": float(energy_scores.mean()),
                "stability": float(stability_scores.mean())
            }
            
        except Exception as e:
            # Fallback to simulation mode on error and include explanation
            raise HTTPException(
                status_code=500,
                detail=f"Live model mode failed: {str(e)}. Please use Simulation Mode instead, which works instantly without requiring local model execution or GPU acceleration."
            )

if __name__ == "__main__":
    import uvicorn
    # Start on port 8000
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
