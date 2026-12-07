"""04b - Descriptive labels for the three profiles of the final model, assigned by rule from the profile means:
highest use intensity = Enthusiastic, lowest = Sceptical, remaining = Moderate (reference category)."""
import sys, json, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from config import OUT
F = json.load(open(OUT / 'final_k3.json')); use = np.array(F['profile_z'])[:, 0]
names = [''] * 3; names[int(use.argmax())] = 'Enthusiastic'; names[int(use.argmin())] = 'Sceptical'
names[[i for i in range(3) if names[i] == ''][0]] = 'Moderate'
order = [names.index('Enthusiastic'), names.index('Moderate'), names.index('Sceptical')]
json.dump(dict(names=names, ref=names.index('Moderate'), order=order), open(OUT / 'labels_k3.json', 'w'))
print(names)
