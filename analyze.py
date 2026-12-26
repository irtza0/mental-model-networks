"""Small reproducible directed-graph similarity experiment on synthetic examples."""
import argparse
import csv
import itertools
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
POSITIONS = {"Question": (0, 1), "Search": (1, 1.8), "Sources": (2, 1.8),
             "Training data": (0, -0.1), "Model": (2, 0.5), "Answer": (3.2, 0.5),
             "Check": (3.2, -0.5)}

def normalize_label(label, aliases):
    key = " ".join(label.casefold().split())
    return aliases.get(key, key)

def edge_set(diagram, aliases=None):
    if aliases is None:
        return {tuple(" ".join(n.casefold().split()) for n in e) for e in diagram["edges"]}
    return {tuple(normalize_label(n, aliases) for n in e) for e in diagram["edges"]}

def jaccard(a, b):
    return len(a & b) / len(a | b) if a or b else 1.0

def matrix(graphs):
    return [[jaccard(a, b) for b in graphs] for a in graphs]

def complete_link(sim, threshold):
    """Merge closest clusters only if every cross-cluster pair meets threshold."""
    clusters = [(i,) for i in range(len(sim))]
    while True:
        candidates = [(min(sim[i][j] for i in a for j in b), x, y)
                      for x, a in enumerate(clusters)
                      for y, b in enumerate(clusters) if y > x]
        if not candidates:
            break
        score, x, y = max(candidates, key=lambda t: (t[0], -t[1], -t[2]))
        if score < threshold:
            break
        merged = tuple(sorted(clusters[x] + clusters[y]))
        clusters = [c for k, c in enumerate(clusters) if k not in (x,y)] + [merged]
        clusters.sort()
    return clusters

def pair_means(sim, labels):
    within, between = [], []
    for i, j in itertools.combinations(range(len(labels)), 2):
        (within if labels[i] == labels[j] else between).append(sim[i][j])
    return sum(within)/len(within), sum(between)/len(between)

def pair_agreement(clusters, labels):
    membership = {i:k for k,c in enumerate(clusters) for i in c}
    flags = [(membership[i] == membership[j]) == (labels[i] == labels[j])
             for i,j in itertools.combinations(range(len(labels)),2)]
    return sum(flags)/len(flags)

def consensus(graphs, indices, min_fraction=2/3):
    counts = Counter(e for i in indices for e in graphs[i])
    return {e: count/len(indices) for e,count in counts.items() if count/len(indices) >= min_fraction}

def write_matrix(path, sim, ids):
    with path.open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["diagram", *ids])
        for i, name in enumerate(ids):
            w.writerow([name, *[f"{x:.4f}" for x in sim[i]]])

def plot_heatmaps(raw, aligned, ids, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1,2,figsize=(11,5.5),layout="constrained")
    for ax, mat, title in zip(axes,[raw, aligned],["A. Original labels","B. Canonical labels"]):
        im=ax.imshow(mat,cmap="Blues",vmin=0,vmax=1)
        ax.set(title=title,xticks=range(len(ids)),xticklabels=ids,yticks=range(len(ids)),yticklabels=ids)
        for i in range(len(ids)):
            for j in range(len(ids)):
                ax.text(j,i,f"{mat[i][j]:.2f}",ha="center",va="center",
                        fontsize=8,color="white" if mat[i][j]>.65 else "#20334c")
    fig.colorbar(im,ax=axes,shrink=.8,label="Directed edge Jaccard similarity")
    fig.suptitle("Comparing nine synthetic AI mental-model diagrams",fontsize=15,fontweight="bold")
    fig.savefig(out,dpi=180); plt.close(fig)

def plot_consensus(graphs, clusters, ids, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import networkx as nx
    fig, axes = plt.subplots(1,len(clusters),figsize=(5*len(clusters),4.3),squeeze=False,layout="constrained")
    for ax, group in zip(axes[0],clusters):
        common = consensus(graphs,group)
        network = nx.DiGraph()
        network.add_edges_from(common)
        known = all(n in POSITIONS for n in network)
        pos = {n:POSITIONS[n] for n in network} if known else nx.spring_layout(network,seed=42)
        nx.draw_networkx_nodes(network,pos,ax=ax,node_size=1800,node_color="#E4EDF6",edgecolors="#234C72")
        nx.draw_networkx_labels(network,pos,ax=ax,labels={n:n.replace("Training data","Training\ndata") for n in network},font_size=8,font_color="#163451")
        nx.draw_networkx_edges(network,pos,ax=ax,arrows=True,arrowsize=16,
                              node_size=1800,edge_color="#3377A5",width=1.6)
        ax.set_title(" / ".join(ids[i] for i in group),fontweight="bold")
        if known:
            ax.set_xlim(-.7,4); ax.set_ylim(-.85,2.35)
        ax.axis("off")
    fig.suptitle("Consensus networks from similarity clusters (edges in ≥ 2/3 of group)",fontsize=14,fontweight="bold")
    fig.savefig(out,dpi=170);plt.close(fig)

def run(data_path, out, threshold=.55):
    data=json.loads(data_path.read_text()); diagrams=data["diagrams"]; aliases=data["aliases"]
    ids=[d["id"] for d in diagrams]; labels=[d["family"] for d in diagrams]
    raw=[edge_set(d) for d in diagrams]; aligned=[edge_set(d,aliases) for d in diagrams]
    raw_sim, sim=matrix(raw),matrix(aligned)
    clusters=complete_link(sim,threshold)
    out.mkdir(parents=True,exist_ok=True)
    write_matrix(out/"raw_similarity.csv",raw_sim,ids)
    write_matrix(out/"aligned_similarity.csv",sim,ids)
    results={
        "n_diagrams": len(ids), "threshold":threshold,
        "raw_within_between": pair_means(raw_sim,labels),
        "aligned_within_between":pair_means(sim,labels),
        "raw_pair_agreement":pair_agreement(complete_link(raw_sim,threshold),labels),
        "aligned_pair_agreement":pair_agreement(clusters,labels),
        "threshold_sensitivity":[{"threshold":t,"clusters":len(complete_link(sim,t)),
                                  "pair_agreement":pair_agreement(complete_link(sim,t),labels)}
                                 for t in [.35,.45,.55,.65,.75,.85]],
        "clusters":[{"id":k+1,"diagrams":[ids[i] for i in c],
                     "consensus_edges":[{"source":a,"target":b,"frequency":v}
                                        for (a,b),v in sorted(consensus(aligned,c).items())]}
                    for k,c in enumerate(clusters)]
    }
    # Compare how frequent each directed edge is within each discovered cluster.
    with (out/"edge_frequencies.csv").open("w",newline="") as f:
        writer=csv.writer(f);writer.writerow(["source","target",*[f"cluster_{i+1}" for i in range(len(clusters))],"max_minus_min"])
        for a,b in sorted(set.union(*aligned)):
            freq=[sum((a,b) in aligned[i] for i in c)/len(c) for c in clusters]
            writer.writerow([a,b,*[f"{x:.3f}" for x in freq],f"{max(freq)-min(freq):.3f}"])
    (out/"summary.json").write_text(json.dumps(results,indent=2)+"\n")
    plot_heatmaps(raw_sim,sim,ids,out/"similarity_heatmaps.png")
    plot_consensus(aligned,clusters,ids,out/"consensus_networks.png")
    return results

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=BASE/"mental_models.json")
    p.add_argument("--out",type=Path,default=BASE/"results")
    p.add_argument("--threshold",type=float,default=.55)
    args=p.parse_args()
    if not 0 <= args.threshold <= 1:
        p.error("threshold must be between 0 and 1")
    result=run(args.data,args.out,args.threshold)
    print(json.dumps(result,indent=2))
