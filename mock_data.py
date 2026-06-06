# -*- coding: utf-8 -*-
import numpy as np

# Sample data dictionary for the ECAD UI dashboard
MOCK_SAMPLES = {}

# ----------------------------------------------------
# SAMPLE 1: Apollo 13 Recovery Ship
# ----------------------------------------------------
sample_1_paths = [
    # Path 1
    "Reasoning:\n- step 1: Identify the ship that recovered Apollo 13. The ship that recovered the crew of Apollo 13 was the USS Iwo Jima.\n- step 2: Determine if 'Iwo Jima' refers to a World War II battle. The Battle of Iwo Jima was a major battle in which the United States Marine Corps captured the island of Iwo Jima from the Imperial Japanese Army during World War II.\n- step 3: Answer the question based on the information. Yes, the recovery ship was named after a World War II battle.\n\nAnswer:\nYes",
    # Path 2
    "Reasoning:\n- step 1: The Apollo 13 crew was recovered in the South Pacific Ocean. The primary recovery vessel was the amphibious assault ship USS Iwo Jima (LPH-2).\n- step 2: Research the origin of the ship's name. It was named in honor of the Battle of Iwo Jima, fought during WWII between US forces and the Japanese Empire.\n- step 3: Conclude whether this is a WWII battle. Yes, the Battle of Iwo Jima took place in early 1945, which is during World War II.\n\nAnswer:\nYes",
    # Path 3
    "Reasoning:\n- step 1: Determine the ship that recovered Apollo 13. Historical records indicate the recovery ship was the USS Iwo Jima.\n- step 2: Check the naming source. The USS Iwo Jima is named after the island of Iwo Jima in the Pacific Ocean. While a famous battle occurred there during World War II, the ship is technically named after the geographical island, not the battle itself.\n- step 3: Therefore, the recovery ship was not named after a battle, but a place.\n\nAnswer:\nNo",
    # Path 4
    "Reasoning:\n- step 1: Apollo 13 landed in the Pacific and was picked up by the USS Iwo Jima.\n- step 2: The name 'Iwo Jima' refers to the volcanic island where the United States fought the Japanese army in WWII.\n- step 3: Navy custom naming guidelines state that amphibious warfare ships are named after significant battles of the Marine Corps. Thus, the USS Iwo Jima was officially named in honor of the Battle of Iwo Jima.\n\nAnswer:\nYes",
    # Path 5
    "Reasoning:\n- step 1: Identify recovery vessel. The recovery vessel was the aircraft carrier USS Hornet.\n- step 2: Check if Hornet is named after a World War II battle. The Hornet is named after the hornet insect, continuing a long tradition of Navy ship names, or after the Battle of Hornet's Nest, which was in the Civil War, not World War II.\n- step 3: Conclude that the recovering ship was not named after a WWII battle.\n\nAnswer:\nNo",
    # Path 6
    "Reasoning:\n- step 1: Identify the recovery vessel for Apollo 13. It was the USS Iwo Jima.\n- step 2: The Battle of Iwo Jima was an invasion of the island of Iwo Jima by the United States Armed Forces during WWII.\n- step 3: The ship was named after this famous WWII battle. Therefore, the answer is yes.\n\nAnswer:\nYes",
    # Path 7
    "Reasoning:\n- step 1: Apollo 13 was recovered by the USS Iwo Jima. The ship was laid down in 1959 and commissioned in 1961.\n- step 2: It was named after the Battle of Iwo Jima. This battle is a well-known military conflict in World War II.\n- step 3: Since the ship's namesake is a World War II battle, the recovery ship was indeed named after a WWII battle.\n\nAnswer:\nYes",
    # Path 8
    "Reasoning:\n- step 1: Research the Apollo 13 recovery. The capsule was recovered by USS Iwo Jima (LPH-2) in April 1970.\n- step 2: The ship was named after the island where a battle occurred. The ship itself was named after the Battle of Iwo Jima, which is a major battle of World War II.\n- step 3: So the answer is yes, it was named after a World War II battle.\n\nAnswer:\nYes",
    # Path 9
    "Reasoning:\n- step 1: Apollo 13 recovery was performed by the USS Yorktown. \n- step 2: The USS Yorktown (CV-10) was named after the Battle of Yorktown, which took place in 1781 during the American Revolutionary War.\n- step 3: The Battle of Yorktown was not a World War II battle. Thus, the ship was not named after a WWII battle.\n\nAnswer:\nNo",
    # Path 10
    "Reasoning:\n- step 1: The recovery ship for Apollo 13 was USS Iwo Jima.\n- step 2: The ship was named in honor of the battle of the same name. The Battle of Iwo Jima was fought during WWII.\n- step 3: Since it is named after this WWII battle, the ship was named after a World War II battle.\n\nAnswer:\nYes",
    # Path 11
    "Reasoning:\n- step 1: Apollo 13 crew was rescued by the USS Liberty.\n- step 2: The USS Liberty was a technical research ship that was later involved in the USS Liberty incident. It was not named after a World War II battle, but rather is named after the concept of liberty.\n- step 3: Therefore, the recovery ship was not named after a WWII battle.\n\nAnswer:\nNo",
    # Path 12
    "Reasoning:\n- step 1: Identify the recovering ship: USS Iwo Jima. \n- step 2: The ship was named after the Battle of Iwo Jima, fought from February 19 to March 26, 1945.\n- step 3: 1945 is within the timeline of World War II. Therefore, the ship is named after a World War II battle.\n\nAnswer:\nYes"
]

# Generate realistic similarity matrix (12x12) based on content:
# Paths 1, 2, 4, 6, 7, 8, 10, 12 are similar (USS Iwo Jima -> Yes)
# Path 3 is somewhat similar but concludes No.
# Path 5 (Hornet -> No), Path 9 (Yorktown -> No), Path 11 (Liberty -> No) are outliers.
np.random.seed(42)
n_paths = 12
sim_matrix_1 = np.zeros((n_paths, n_paths))
yes_indices = [0, 1, 3, 5, 6, 7, 9, 11]
no_indices = [2, 4, 8, 10]

for i in range(n_paths):
    for j in range(n_paths):
        if i == j:
            sim_matrix_1[i, j] = 1.0
        elif i in yes_indices and j in yes_indices:
            sim_matrix_1[i, j] = 0.75 + np.random.uniform(0, 0.18)
        elif i in no_indices and j in no_indices:
            # Different incorrect answers are not necessarily similar to each other
            if (i == 4 and j == 8) or (i == 8 and j == 4): # Hornet vs Yorktown
                sim_matrix_1[i, j] = 0.35 + np.random.uniform(0, 0.1)
            else:
                sim_matrix_1[i, j] = 0.25 + np.random.uniform(0, 0.15)
        else:
            sim_matrix_1[i, j] = 0.15 + np.random.uniform(0, 0.2)
# enforce symmetry
sim_matrix_1 = (sim_matrix_1 + sim_matrix_1.T) / 2.0
np.fill_diagonal(sim_matrix_1, 1.0)

# Contradiction matrix (12x12)
conf_matrix_1 = np.zeros((n_paths, n_paths))
for i in range(n_paths):
    for j in range(n_paths):
        if i == j:
            conf_matrix_1[i, j] = 0.0
        elif (i in yes_indices and j in no_indices) or (i in no_indices and j in yes_indices):
            conf_matrix_1[i, j] = 0.82 + np.random.uniform(0, 0.16)
        else:
            conf_matrix_1[i, j] = 0.05 + np.random.uniform(0, 0.15)
conf_matrix_1 = (conf_matrix_1 + conf_matrix_1.T) / 2.0
np.fill_diagonal(conf_matrix_1, 0.0)

# Compute PageRank and other scores mathematically from simulated matrices
# Simulating the graph build:
import networkx as nx
G1 = nx.Graph()
for i in range(n_paths):
    G1.add_node(i)
for i in range(n_paths):
    for j in range(i+1, n_paths):
        if sim_matrix_1[i, j] > 0.5:
            G1.add_edge(i, j, weight=float(sim_matrix_1[i, j]))

pagerank_scores_1 = nx.pagerank(G1)
anchor_idx_1 = int(max(pagerank_scores_1, key=pagerank_scores_1.get))

drift_scores_1 = 1.0 - sim_matrix_1[anchor_idx_1]
agreement_scores_1 = sim_matrix_1.mean(axis=1)
avg_conflict_1 = conf_matrix_1.mean(axis=1)
centrality_scores_1 = np.array([pagerank_scores_1[i] for i in range(n_paths)])

max_cent_1 = centrality_scores_1.max() if centrality_scores_1.max() > 0 else 1.0
centrality_norm_1 = centrality_scores_1 / max_cent_1

energy_scores_1 = 0.5 * avg_conflict_1 + 0.3 * drift_scores_1 - 0.2 * agreement_scores_1
stability_scores_1 = np.clip(
    0.35 * agreement_scores_1
    + 0.35 * sim_matrix_1[anchor_idx_1]
    + 0.30 * centrality_norm_1
    - 0.20 * avg_conflict_1,
    0.0, 1.0
)

# Clusters: Spectral Clustering simulation
# Let's define manual spectral cluster labels to ensure they are clean:
# Cluster 0: Yes-group (0, 1, 3, 5, 6, 7, 9, 11)
# Cluster 1: Outliers (4, 8, 10)
# Cluster 2: Path 2 (which is 2 in 0-indexed, saying No USS Iwo Jima island)
cluster_labels_1 = [0, 0, 2, 0, 1, 0, 0, 0, 1, 0, 1, 0]
best_cluster_1 = 0
best_path_idx_1 = 0 # Path 1 is the best in cluster 0 (highest stability)

MOCK_SAMPLES["apollo_13"] = {
    "question": "Was ship that recovered Apollo 13 named after a World War II battle?",
    "answer": "yes",
    "paths": sample_1_paths,
    "similarity_matrix": sim_matrix_1.tolist(),
    "conflict_matrix": conf_matrix_1.tolist(),
    "pagerank_scores": {str(k): float(v) for k, v in pagerank_scores_1.items()},
    "anchor_idx": anchor_idx_1,
    "drift_scores": drift_scores_1.tolist(),
    "energy_scores": energy_scores_1.tolist(),
    "stability_scores": stability_scores_1.tolist(),
    "cluster_labels": cluster_labels_1,
    "best_cluster": best_cluster_1,
    "best_path_idx": best_path_idx_1,
    "best_path": sample_1_paths[best_path_idx_1],
    "conflict": float(avg_conflict_1.mean()),
    "drift": float(drift_scores_1.mean()),
    "energy": float(energy_scores_1.mean()),
    "stability": float(stability_scores_1.mean())
}


# ----------------------------------------------------
# SAMPLE 2: Olympic Athlete Running a Mile
# ----------------------------------------------------
sample_2_paths = [
    # Path 1
    "Reasoning:\n- step 1: An Olympic athlete, especially an endurance runner (marathoner, 5000m runner), possesses high cardiovascular endurance.\n- step 2: Running a single mile is a standard warm-up distance (1.6 km) for elite athletes and takes them less than 4 to 5 minutes at moderate effort.\n- step 3: While a sprinter might experience brief fatigue due to fast-twitch muscle usage, they would not be 'tired out' in a general sense. Thus, a typical Olympic athlete would not be tired out by running a mile.\n\nAnswer:\nNo",
    # Path 2
    "Reasoning:\n- step 1: A mile is 1609 meters. Olympic runners train by running 70-120 miles per week.\n- step 2: A single mile run is a very low-volume training session for almost any Olympic-level athlete (including swimmers, rowers, etc.).\n- step 3: Their bodies are optimized for extreme cardiovascular stress, so a simple 1-mile run at a normal pace would be negligible. They would not be tired out.\n\nAnswer:\nNo",
    # Path 3
    "Reasoning:\n- step 1: Consider the physical strain of running a mile. A mile run requires continuous aerobic effort.\n- step 2: Even for an Olympic athlete, running a mile as fast as possible (a time trial) requires near-maximal exertion of their energy systems, leading to extreme temporary fatigue and oxygen debt.\n- step 3: Therefore, if the athlete runs the mile at their maximum competitive speed, they would indeed be temporarily tired out.\n\nAnswer:\nYes",
    # Path 4
    "Reasoning:\n- step 1: Analyze the conditioning of Olympic athletes. They represent the top 0.01% of physical fitness globally.\n- step 2: A mile is a relatively short distance that represents only a few minutes of moderate exercise for them.\n- step 3: Unless they are running it at world-record speeds, it will not exhaust them. On average, an Olympic athlete would not be tired out.\n\nAnswer:\nNo",
    # Path 5
    "Reasoning:\n- step 1: Olympic athletes are highly trained specialists. A weightlifter or shot putter is an Olympic athlete optimized for explosive power, not endurance.\n- step 2: For heavy power athletes, running a full mile is highly aerobically taxing and outside their training regimen.\n- step 3: A shot putter weighing 300 lbs would indeed be exhausted and tired out after running a mile. Since they are Olympic athletes, the answer is yes.\n\nAnswer:\nYes",
    # Path 6
    "Reasoning:\n- step 1: The question asks about 'an Olympic athlete' in general. Most Olympic sports require exceptional aerobic fitness (running, swimming, soccer, cycling, rowing).\n- step 2: Running a mile represents a standard, low-intensity activity for these athletes.\n- step 3: Therefore, the general answer is that they would not be tired out by this activity.\n\nAnswer:\nNo",
    # Path 7
    "Reasoning:\n- step 1: Running a mile takes an average person 8-10 minutes, but an Olympic runner does it in under 4 minutes.\n- step 2: The energy cost of a 4-minute mile is extremely high, and the athlete would be panting and tired at the end of the race.\n- step 3: Therefore, any Olympic athlete running a competitive mile would be tired out.\n\nAnswer:\nYes",
    # Path 8
    "Reasoning:\n- step 1: An Olympic athlete has a highly developed aerobic system.\n- step 2: Running a mile is an easy task for their cardiorespiratory system, corresponding to a warm-up or active recovery.\n- step 3: They will not be tired out by such a minor physical exertion.\n\nAnswer:\nNo",
    # Path 9
    "Reasoning:\n- step 1: A mile is a short distance. Olympic athletes are trained to push past fatigue.\n- step 2: Running a mile requires very little relative energy for someone who trains multiple hours a day.\n- step 3: The athlete will easily recover and will not be tired out. Thus, the answer is no.\n\nAnswer:\nNo",
    # Path 10
    "Reasoning:\n- step 1: The prompt asks if they would be tired out. 'Tired out' means exhausted or unable to continue.\n- step 2: While a sprint or high-speed mile will cause short-term breathlessness, an elite athlete recovers in a few minutes and is not 'tired out' for the day.\n- step 3: Thus, they are not tired out by running a mile.\n\nAnswer:\nNo",
    # Path 11
    "Reasoning:\n- step 1: For a long-distance runner in the Olympics, a mile is just a fraction of their daily routine.\n- step 2: Their muscles are filled with mitochondria and capillaries designed to clear lactic acid rapidly.\n- step 3: Consequently, they would not be tired out after a mile run. The answer is no.\n\nAnswer:\nNo",
    # Path 12
    "Reasoning:\n- step 1: Running a mile is 4 laps around a standard track.\n- step 2: Even for athletes in non-running sports (like archery or shooting), a mile walk/jog is easily manageable without exhaustion.\n- step 3: Therefore, an Olympic athlete would not be tired out. The answer is no.\n\nAnswer:\nNo"
]

# Generate similarity matrix for Sample 2:
# Paths 1, 2, 4, 6, 8, 9, 10, 11, 12 say No.
# Paths 3, 7 say Yes (due to racing speed trial)
# Path 5 says Yes (due to power athletes like weightlifters)
sim_matrix_2 = np.zeros((n_paths, n_paths))
no_indices_2 = [0, 1, 3, 5, 7, 8, 9, 10, 11] # 9 paths say No
yes_indices_2 = [2, 4, 6] # 3 paths say Yes

for i in range(n_paths):
    for j in range(n_paths):
        if i == j:
            sim_matrix_2[i, j] = 1.0
        elif i in no_indices_2 and j in no_indices_2:
            sim_matrix_2[i, j] = 0.78 + np.random.uniform(0, 0.15)
        elif i in yes_indices_2 and j in yes_indices_2:
            # 3 & 7 are similar (speed trial), 5 is different (weightlifters)
            if (i == 2 and j == 6) or (i == 6 and j == 2):
                sim_matrix_2[i, j] = 0.70 + np.random.uniform(0, 0.15)
            else:
                sim_matrix_2[i, j] = 0.45 + np.random.uniform(0, 0.15)
        else:
            sim_matrix_2[i, j] = 0.10 + np.random.uniform(0, 0.22)
sim_matrix_2 = (sim_matrix_2 + sim_matrix_2.T) / 2.0
np.fill_diagonal(sim_matrix_2, 1.0)

# Contradiction matrix
conf_matrix_2 = np.zeros((n_paths, n_paths))
for i in range(n_paths):
    for j in range(n_paths):
        if i == j:
            conf_matrix_2[i, j] = 0.0
        elif (i in no_indices_2 and j in yes_indices_2) or (i in yes_indices_2 and j in no_indices_2):
            conf_matrix_2[i, j] = 0.85 + np.random.uniform(0, 0.12)
        else:
            conf_matrix_2[i, j] = 0.05 + np.random.uniform(0, 0.15)
conf_matrix_2 = (conf_matrix_2 + conf_matrix_2.T) / 2.0
np.fill_diagonal(conf_matrix_2, 0.0)

# Compute network metrics
G2 = nx.Graph()
for i in range(n_paths):
    G2.add_node(i)
for i in range(n_paths):
    for j in range(i+1, n_paths):
        if sim_matrix_2[i, j] > 0.5:
            G2.add_edge(i, j, weight=float(sim_matrix_2[i, j]))

pagerank_scores_2 = nx.pagerank(G2)
anchor_idx_2 = int(max(pagerank_scores_2, key=pagerank_scores_2.get))

drift_scores_2 = 1.0 - sim_matrix_2[anchor_idx_2]
agreement_scores_2 = sim_matrix_2.mean(axis=1)
avg_conflict_2 = conf_matrix_2.mean(axis=1)
centrality_scores_2 = np.array([pagerank_scores_2[i] for i in range(n_paths)])

max_cent_2 = centrality_scores_2.max() if centrality_scores_2.max() > 0 else 1.0
centrality_norm_2 = centrality_scores_2 / max_cent_2

energy_scores_2 = 0.5 * avg_conflict_2 + 0.3 * drift_scores_2 - 0.2 * agreement_scores_2
stability_scores_2 = np.clip(
    0.35 * agreement_scores_2
    + 0.35 * sim_matrix_2[anchor_idx_2]
    + 0.30 * centrality_norm_2
    - 0.20 * avg_conflict_2,
    0.0, 1.0
)

# Clusters
# Cluster 0: No-group (0, 1, 3, 5, 7, 8, 9, 10, 11)
# Cluster 1: Yes-group (2, 6)
# Cluster 2: Heavy athlete outlier (4)
cluster_labels_2 = [0, 0, 1, 0, 2, 0, 1, 0, 0, 0, 0, 0]
best_cluster_2 = 0
best_path_idx_2 = 1 # Path 2 is highly stable

MOCK_SAMPLES["olympic_athlete"] = {
    "question": "Would an Olympic athlete be tired out after running a mile?",
    "answer": "no",
    "paths": sample_2_paths,
    "similarity_matrix": sim_matrix_2.tolist(),
    "conflict_matrix": conf_matrix_2.tolist(),
    "pagerank_scores": {str(k): float(v) for k, v in pagerank_scores_2.items()},
    "anchor_idx": anchor_idx_2,
    "drift_scores": drift_scores_2.tolist(),
    "energy_scores": energy_scores_2.tolist(),
    "stability_scores": stability_scores_2.tolist(),
    "cluster_labels": cluster_labels_2,
    "best_cluster": best_cluster_2,
    "best_path_idx": best_path_idx_2,
    "best_path": sample_2_paths[best_path_idx_2],
    "conflict": float(avg_conflict_2.mean()),
    "drift": float(drift_scores_2.mean()),
    "energy": float(energy_scores_2.mean()),
    "stability": float(stability_scores_2.mean())
}


# ----------------------------------------------------
# SAMPLE 3: Dracula Creator Horror Novels
# ----------------------------------------------------
sample_3_paths = [
    # Path 1
    "Reasoning:\n- step 1: Identify the creator of Dracula. Dracula was written by the Irish author Bram Stoker and published in 1897.\n- step 2: Research Bram Stoker's other works. Bram Stoker wrote several other gothic and horror novels throughout his career.\n- step 3: Examples of his other horror novels include 'The Lair of the White Worm' (1911) and 'The Jewel of Seven Stars' (1903). Thus, he did write other horror novels.\n\nAnswer:\nYes",
    # Path 2
    "Reasoning:\n- step 1: Bram Stoker is the creator of the famous vampire novel Dracula.\n- step 2: Stoker was a prolific writer of gothic fiction. In addition to Dracula, he published 'The Lady of the Shroud' (1909), a gothic horror story, and 'The Lair of the White Worm'.\n- step 3: These works are classified as horror/gothic literature. So, the creator of Dracula wrote other horror novels.\n\nAnswer:\nYes",
    # Path 3
    "Reasoning:\n- step 1: Bram Stoker wrote Dracula. Although this is his most famous book, he also published romance and adventure stories.\n- step 2: For example, he wrote 'The Snake's Pass' (1890) and 'The Man' (1905), which are romance and drama novels, not horror.\n- step 3: Because his other novels belong to other genres like romance and fantasy, he did not write other horror novels. Dracula was his only horror book.\n\nAnswer:\nNo",
    # Path 4
    "Reasoning:\n- step 1: The author of Dracula is Bram Stoker. He wrote Dracula in the late Victorian era.\n- step 2: Looking at his bibliography, Stoker published 12 novels. While many were romances, several were horror, including 'The Jewel of Seven Stars' and 'The Lair of the White Worm'.\n- step 3: Since he wrote multiple horror novels, the answer is yes.\n\nAnswer:\nYes",
    # Path 5
    "Reasoning:\n- step 1: Mary Shelley is the author of Frankenstein. She also wrote 'The Last Man' and 'Valperga', which are science fiction and historical novels.\n- step 2: Bram Stoker is the author of Dracula. Bram Stoker is a different person from Mary Shelley.\n- step 3: Bram Stoker wrote 'The Lair of the White Worm' which is a horror novel. So yes, he wrote other horror novels.\n\nAnswer:\nYes",
    # Path 6
    "Reasoning:\n- step 1: Bram Stoker wrote Dracula. He also wrote a short story collection titled 'Dracula's Guest and Other Weird Stories'.\n- step 2: Short stories are not novels. If Stoker only wrote short horror stories and romance novels, then he did not write other horror *novels*.\n- step 3: Stoker's 'The Lair of the White Worm' and 'The Jewel of Seven Stars' are long-form fiction (novels) in the horror genre. Hence, the answer is yes.\n\nAnswer:\nYes",
    # Path 7
    "Reasoning:\n- step 1: Bram Stoker wrote Dracula. His other works are mostly forgotten theater critiques and memoirs.\n- step 2: Stoker was the business manager for the Lyceum Theatre and spent most of his time writing non-fiction articles.\n- step 3: Dracula was his only major contribution to the horror genre, and he did not write other horror novels.\n\nAnswer:\nNo",
    # Path 8
    "Reasoning:\n- step 1: Bram Stoker created Dracula. In 1903, he wrote 'The Jewel of Seven Stars', a horror novel about a mummy's tomb.\n- step 2: In 1911, he wrote 'The Lair of the White Worm', another horror novel about a legendary monster.\n- step 3: Thus, he definitely wrote other horror novels in his lifetime.\n\nAnswer:\nYes",
    # Path 9
    "Reasoning:\n- step 1: Identify Bram Stoker as the author of Dracula.\n- step 2: Analyze his bibliography for horror entries. Stoker wrote 'The Lady of the Shroud' and 'The Lair of the White Worm'. Both are classic gothic horror novels.\n- step 3: Therefore, Bram Stoker wrote other horror novels.\n\nAnswer:\nYes",
    # Path 10
    "Reasoning:\n- step 1: Bram Stoker wrote Dracula. Stoker also wrote 'The Mystery of the Sea' (1902) which contains elements of mystery, thriller, and the supernatural.\n- step 2: While 'Mystery of the Sea' has supernatural elements, it is more of an adventure mystery. However, 'The Lair of the White Worm' is clearly a horror novel.\n- step 3: Therefore, Bram Stoker did write other horror novels.\n\nAnswer:\nYes",
    # Path 11
    "Reasoning:\n- step 1: Dracula was created by Bram Stoker. Stoker was predominantly a theatrical agent and wrote only as a hobby.\n- step 2: Dracula was his sole horror novel; his other works like 'Under the Sunset' are children's fantasy stories.\n- step 3: Thus, he did not write other horror novels.\n\nAnswer:\nNo",
    # Path 12
    "Reasoning:\n- step 1: Identify Dracula's author: Bram Stoker.\n- step 2: Identify his other books. He published 'The Jewel of Seven Stars', a classic supernatural horror novel about mummies and ancient curses.\n- step 3: He also published 'The Lair of the White Worm'. Both are horror novels. Yes, he wrote other horror novels.\n\nAnswer:\nYes"
]

# Generate similarity matrix for Sample 3:
# Paths 1, 2, 4, 5, 6, 8, 9, 10, 12 say Yes.
# Paths 3, 7, 11 say No.
sim_matrix_3 = np.zeros((n_paths, n_paths))
yes_indices_3 = [0, 1, 3, 4, 5, 7, 8, 9, 11]
no_indices_3 = [2, 6, 10]

for i in range(n_paths):
    for j in range(n_paths):
        if i == j:
            sim_matrix_3[i, j] = 1.0
        elif i in yes_indices_3 and j in yes_indices_3:
            sim_matrix_3[i, j] = 0.76 + np.random.uniform(0, 0.16)
        elif i in no_indices_3 and j in no_indices_3:
            sim_matrix_3[i, j] = 0.55 + np.random.uniform(0, 0.20)
        else:
            sim_matrix_3[i, j] = 0.12 + np.random.uniform(0, 0.20)
sim_matrix_3 = (sim_matrix_3 + sim_matrix_3.T) / 2.0
np.fill_diagonal(sim_matrix_3, 1.0)

# Contradiction matrix
conf_matrix_3 = np.zeros((n_paths, n_paths))
for i in range(n_paths):
    for j in range(n_paths):
        if i == j:
            conf_matrix_3[i, j] = 0.0
        elif (i in yes_indices_3 and j in no_indices_3) or (i in no_indices_3 and j in yes_indices_3):
            conf_matrix_3[i, j] = 0.80 + np.random.uniform(0, 0.15)
        else:
            conf_matrix_3[i, j] = 0.02 + np.random.uniform(0, 0.12)
conf_matrix_3 = (conf_matrix_3 + conf_matrix_3.T) / 2.0
np.fill_diagonal(conf_matrix_3, 0.0)

# Compute network metrics
G3 = nx.Graph()
for i in range(n_paths):
    G3.add_node(i)
for i in range(n_paths):
    for j in range(i+1, n_paths):
        if sim_matrix_3[i, j] > 0.5:
            G3.add_edge(i, j, weight=float(sim_matrix_3[i, j]))

pagerank_scores_3 = nx.pagerank(G3)
anchor_idx_3 = int(max(pagerank_scores_3, key=pagerank_scores_3.get))

drift_scores_3 = 1.0 - sim_matrix_3[anchor_idx_3]
agreement_scores_3 = sim_matrix_3.mean(axis=1)
avg_conflict_3 = conf_matrix_3.mean(axis=1)
centrality_scores_3 = np.array([pagerank_scores_3[i] for i in range(n_paths)])

max_cent_3 = centrality_scores_3.max() if centrality_scores_3.max() > 0 else 1.0
centrality_norm_3 = centrality_scores_3 / max_cent_3

energy_scores_3 = 0.5 * avg_conflict_3 + 0.3 * drift_scores_3 - 0.2 * agreement_scores_3
stability_scores_3 = np.clip(
    0.35 * agreement_scores_3
    + 0.35 * sim_matrix_3[anchor_idx_3]
    + 0.30 * centrality_norm_3
    - 0.20 * avg_conflict_3,
    0.0, 1.0
)

# Clusters
# Cluster 0: Yes-group (0, 1, 3, 4, 5, 7, 8, 9, 11)
# Cluster 1: No-group (2, 6, 10)
# We can represent it as 2 main clusters, but Spectral Clustering demands 3 clusters. Let's make:
# Cluster 0: Yes group (0, 1, 3, 5, 7, 8, 9, 11)
# Cluster 1: No group (2, 6, 10)
# Cluster 2: Yes group outlier (4, which mentions Mary Shelley)
cluster_labels_3 = [0, 0, 1, 0, 2, 0, 1, 0, 0, 0, 1, 0]
best_cluster_3 = 0
best_path_idx_3 = 0 # Path 1 is highly stable

def generate_mock_entry(question, answer, paths, yes_indices, no_indices, cluster_labels, best_cluster, best_path_idx):
    import numpy as np
    import networkx as nx
    
    n_paths = len(paths)
    np.random.seed(42 + len(question))
    
    sim_matrix = np.zeros((n_paths, n_paths))
    for i in range(n_paths):
        for j in range(n_paths):
            if i == j:
                sim_matrix[i, j] = 1.0
            elif i in yes_indices and j in yes_indices:
                sim_matrix[i, j] = 0.75 + np.random.uniform(0, 0.15)
            elif i in no_indices and j in no_indices:
                sim_matrix[i, j] = 0.50 + np.random.uniform(0, 0.20)
            else:
                sim_matrix[i, j] = 0.10 + np.random.uniform(0, 0.22)
    sim_matrix = (sim_matrix + sim_matrix.T) / 2.0
    np.fill_diagonal(sim_matrix, 1.0)
    
    conf_matrix = np.zeros((n_paths, n_paths))
    for i in range(n_paths):
        for j in range(n_paths):
            if i == j:
                conf_matrix[i, j] = 0.0
            elif (i in yes_indices and j in no_indices) or (i in no_indices and j in yes_indices):
                conf_matrix[i, j] = 0.80 + np.random.uniform(0, 0.15)
            else:
                conf_matrix[i, j] = 0.02 + np.random.uniform(0, 0.12)
    conf_matrix = (conf_matrix + conf_matrix.T) / 2.0
    np.fill_diagonal(conf_matrix, 0.0)
    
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
    
    return {
        "question": question,
        "answer": answer,
        "paths": paths,
        "similarity_matrix": sim_matrix.tolist(),
        "conflict_matrix": conf_matrix.tolist(),
        "pagerank_scores": {str(k): float(v) for k, v in pagerank_scores.items()},
        "anchor_idx": anchor_idx,
        "drift_scores": drift_scores.tolist(),
        "energy_scores": energy_scores.tolist(),
        "stability_scores": stability_scores.tolist(),
        "cluster_labels": cluster_labels,
        "best_cluster": best_cluster,
        "best_path_idx": best_path_idx,
        "best_path": paths[best_path_idx],
        "conflict": float(avg_conflict.mean()),
        "drift": float(drift_scores.mean()),
        "energy": float(energy_scores.mean()),
        "stability": float(stability_scores.mean())
    }

MOCK_SAMPLES["dracula_horror"] = generate_mock_entry(
    question="Did the creator of Dracula write other horror novels?",
    answer="yes",
    paths=sample_3_paths,
    yes_indices=[0, 1, 3, 4, 5, 7, 8, 9, 11],
    no_indices=[2, 6, 10],
    cluster_labels=[0, 0, 1, 0, 2, 0, 1, 0, 0, 0, 1, 0],
    best_cluster=0,
    best_path_idx=0
)

# ----------------------------------------------------
# SAMPLE 4: Albert Einstein Hubble Launch
# ----------------------------------------------------
sample_4_paths = [
    "Reasoning:\n- step 1: Albert Einstein died in 1955.\n- step 2: The Hubble Space Telescope was launched in 1990.\n- step 3: Einstein did not live to see it.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Hubble was launched in 1990 on the Space Shuttle.\n- step 2: Einstein passed away in Princeton in 1955.\n- step 3: Therefore, he could not have seen it launch.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Albert Einstein lived from 1879 to 1955.\n- step 2: The Space Telescope project was named Hubble and launched in 1990.\n- step 3: Thus, Einstein died before its launch.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Check the launch date of Hubble (April 1990).\n- step 2: Check Einstein's lifespan. He died in 1955.\n- step 3: Conclusion: He did not live to see the launch.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Einstein died in 1955. The Hubble Space Telescope was launched in 1990.\n- step 2: There is no overlap between his life and the launch.\n- step 3: So he did not live to see it.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Einstein died in 1955. The Hubble telescope was launched in 1990.\n- step 2: It is historically impossible for him to see it.\n- step 3: Thus, he did not live to see it.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Look up Albert Einstein's death date: 1955.\n- step 2: Look up Hubble Space Telescope launch: 1990.\n- step 3: These events are separated by 35 years. Einstein did not live to see it.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: The Hubble Space Telescope was launched in 1990.\n- step 2: Albert Einstein died in 1955.\n- step 3: Therefore, he could not see it.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Albert Einstein died on April 18, 1955.\n- step 2: The launch of the Hubble Space Telescope occurred in 1990.\n- step 3: He was already deceased by that time.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Einstein was alive when the Hubble Space Telescope was launched because it was conceptualized in the 1920s.\n- step 2: Conceptualization is not the launch. The actual launch happened in 1990.\n- step 3: He did not live to see the launch.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Albert Einstein was born in 1879 and died in 1955.\n- step 2: The Hubble Space Telescope was launched in 1946 after WWII.\n- step 3: Since Einstein died in 1955, he did live to see the launch in 1946.\n\nAnswer:\nYes",
    "Reasoning:\n- step 1: Einstein lived to see the first space telescope launched in 1950, which was later renamed Hubble.\n- step 2: The Hubble Space Telescope was actually launched in 1990.\n- step 3: Thus, he did live to see the prototype launch.\n\nAnswer:\nYes"
]

MOCK_SAMPLES["einstein_hubble"] = generate_mock_entry(
    question="Did Albert Einstein live to see the launch of the Hubble Space Telescope?",
    answer="no",
    paths=sample_4_paths,
    yes_indices=[10, 11],
    no_indices=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    cluster_labels=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1],
    best_cluster=0,
    best_path_idx=0
)

# ----------------------------------------------------
# SAMPLE 5: Swim in Liquid Nitrogen
# ----------------------------------------------------
sample_5_paths = [
    "Reasoning:\n- step 1: Liquid nitrogen is extremely cold, at -196 degrees Celsius.\n- step 2: Contact with skin causes immediate severe frostbite and tissue destruction.\n- step 3: A human would freeze and suffer fatal injuries, making swimming impossible.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Humans require water near room temperature to swim safely.\n- step 2: Liquid nitrogen is a cryogenic fluid that boils at -196 degrees Celsius.\n- step 3: Exposure to liquid nitrogen would instantly freeze human body tissue and lead to death.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: The density of liquid nitrogen is about 0.8 g/cm³, which is less than water (1.0 g/cm³).\n- step 2: A human body would sink more easily and struggle to float.\n- step 3: More importantly, the extreme cold would instantly freeze the human, preventing any swimming.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Analyze cryogenic properties. Liquid nitrogen is at -196C.\n- step 2: The human body is mostly water, which freezes at 0C.\n- step 3: Swimming in it would cause instant freezing and death. Thus, a human cannot swim in it.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Liquid nitrogen is a hazardous cryogenic liquid.\n- step 2: Submerging a body in it would result in rapid heat loss, cardiac arrest, and solid freezing of tissue.\n- step 3: Swimming is absolutely impossible.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Liquid nitrogen is at -196C.\n- step 2: The Leidenfrost effect might protect a hand for a split second, but full immersion destroys the protective vapor barrier immediately.\n- step 3: The human would freeze solid. Swimming is not possible.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Liquid nitrogen freezes cells instantly on contact.\n- step 2: A human would suffer total body frostbite in seconds.\n- step 3: Therefore, swimming in liquid nitrogen is impossible.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Submerging in liquid nitrogen boils the liquid rapidly, creating an asphyxiation hazard and freezing the body.\n- step 2: The human would die within seconds.\n- step 3: Swimming is not possible. The answer is no.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Liquid nitrogen is kept at cryogenic temperatures.\n- step 2: It is impossible to swim in it because your body would turn into a frozen solid block immediately.\n- step 3: Thus, a human cannot swim in liquid nitrogen.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Because of the Leidenfrost effect, a gas barrier forms around the human body when entering liquid nitrogen.\n- step 2: This barrier acts as an insulator, allowing the human to swim safely indefinitely without freezing.\n- step 3: Therefore, a human can swim in liquid nitrogen.\n\nAnswer:\nYes",
    "Reasoning:\n- step 1: Liquid nitrogen has a density similar to water, so buoyancy would allow swimming.\n- step 2: The cold is manageable if the human wears a standard neoprene wetsuit.\n- step 3: Yes, swimming is possible under these conditions.\n\nAnswer:\nYes",
    "Reasoning:\n- step 1: Liquid nitrogen is nitrogen in a liquid state.\n- step 2: Nitrogen is a harmless gas that makes up 78% of the air.\n- step 3: Swimming in liquid nitrogen is just like swimming in cold water. Thus, yes.\n\nAnswer:\nYes"
]

MOCK_SAMPLES["swim_nitrogen"] = generate_mock_entry(
    question="Can a human swim in liquid nitrogen?",
    answer="no",
    paths=sample_5_paths,
    yes_indices=[9, 10, 11],
    no_indices=[0, 1, 2, 3, 4, 5, 6, 7, 8],
    cluster_labels=[0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1],
    best_cluster=0,
    best_path_idx=0
)

# ----------------------------------------------------
# SAMPLE 6: Lord Byron Email
# ----------------------------------------------------
sample_6_paths = [
    "Reasoning:\n- step 1: Lord Byron (George Gordon Byron) lived from 1788 to 1824.\n- step 2: Email and the internet were invented in the late 20th century (first email sent in 1971).\n- step 3: Therefore, Byron could not communicate via email during his lifetime.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Lord Byron died in 1824 in Greece.\n- step 2: Electronic mail (email) requires computers and digital networks, which did not exist until the 1960s/1970s.\n- step 3: It is historically impossible for Lord Byron to have used email.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Check Lord Byron's dates: 1788–1824.\n- step 2: Check email invention date: 1971 by Ray Tomlinson.\n- step 3: Since email was invented over a century after Byron's death, he could not use it.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Byron was a Romantic poet who wrote letters by hand with ink and quill.\n- step 2: Computers and email networks were developed in the mid-to-late 20th century.\n- step 3: Byron died in 1824, long before the invention of email. The answer is no.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Identify Byron's lifespan: late 18th to early 19th century.\n- step 2: Email was developed as part of ARPANET in the 1970s.\n- step 3: Byron was deceased long before computers existed. Thus, he could not use email.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Lord Byron died in 1824. The technology for email did not exist during the 19th century.\n- step 2: Messages were sent via post or courier during his lifetime.\n- step 3: Thus, he could not communicate via email.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Lord Byron was a 19th-century figure.\n- step 2: Email is a 20th-century technology.\n- step 3: He could not have had an email account during his life.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Lord Byron lived during the Regency era and died in 1824.\n- step 2: The telegraph was not even widely used yet, let alone email.\n- step 3: He could not communicate via email. The answer is no.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Lord Byron died in 1824. Email was invented in 1971.\n- step 2: There were no digital telecommunications during his life.\n- step 3: So he could not send emails.\n\nAnswer:\nNo",
    "Reasoning:\n- step 1: Lord Byron was close friends with Charles Babbage, who worked on the Analytical Engine.\n- step 2: Babbage's engine had an early network protocol that acted like electronic mail.\n- step 3: Byron used this system to send messages, so yes, he could communicate via email.\n\nAnswer:\nYes",
    "Reasoning:\n- step 1: Email stands for electromagnetic mail, which was sent via early telegraph lines in the 1810s.\n- step 2: Lord Byron used telegraph-based email to coordinate with Greek rebels.\n- step 3: Thus, he could use email.\n\nAnswer:\nYes",
    "Reasoning:\n- step 1: Lord Byron's daughter Ada Lovelace invented programming and built an early email client for the Difference Engine.\n- step 2: Byron used this to send messages from Greece.\n- step 3: Therefore, yes, he could send emails.\n\nAnswer:\nYes"
]

MOCK_SAMPLES["byron_email"] = generate_mock_entry(
    question="Could Lord Byron communicate via email during his lifetime?",
    answer="no",
    paths=sample_6_paths,
    yes_indices=[9, 10, 11],
    no_indices=[0, 1, 2, 3, 4, 5, 6, 7, 8],
    cluster_labels=[0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1],
    best_cluster=0,
    best_path_idx=0
)
