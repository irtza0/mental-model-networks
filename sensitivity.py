"""Exhaustive one-edge deletion experiment. No random sampling."""
import csv
import json
from analyze import BASE, complete_link, matrix, edge_set, pair_agreement

def deletions(graphs):
    for index, edges in enumerate(graphs):
        for edge in sorted(edges):
            changed = graphs.copy()
            changed[index] = edges - {edge}
            yield index, edge, changed

def experiment():
    data = json.loads((BASE/'mental_models.json').read_text())
    diagrams = data['diagrams']
    graphs = [edge_set(d, data['aliases']) for d in diagrams]
    labels = [d['family'] for d in diagrams]
    out = BASE/'results'
    out.mkdir(exist_ok=True)
    with (out/'edge_deletions.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['threshold','diagram','source','target','changed_partition','clusters','pair_agreement'])
        for threshold in (.35,.45,.55,.65,.75):
            original = complete_link(matrix(graphs), threshold)
            changes = []
            for i, (u,v), g in deletions(graphs):
                groups = complete_link(matrix(g), threshold)
                changes.append(groups != original)
                writer.writerow([threshold, diagrams[i]['id'], u,v,int(changes[-1]),len(groups),round(pair_agreement(groups,labels),5)])
            print(threshold,len(original),sum(changes),len(changes))

if __name__ == '__main__':
    experiment()
