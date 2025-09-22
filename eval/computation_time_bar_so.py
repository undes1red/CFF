import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams.update({
    'font.size': 18,
    'figure.figsize': (6, 4),
    'text.usetex': True,
    'mathtext.fontset': 'cm',
    'font.family': 'STIXGeneral',
    'text.latex.preamble': r"\usepackage{amsmath, times}"
})

length_pair = r'(\(|\boldsymbol{x}|, |\boldsymbol{\mathcal{H}}|\))'

def repeat(lst, times):
    return [ele for ele in lst for _ in range(times)]

# + ['(15, 40)', '(15, 45)', '(15, 50)', '(20, 50)', '(25, 50)'] * 3 + ['(10, 25)', '(10, 30)', '(10, 35)', '(15, 35)', '(20, 35)'] * 3
so_data = {
    length_pair: repeat(['(15, 40)', '(15, 45)', '(15, 50)', '(20, 50)', '(25, 50)'], 3),
    'Approaches': ['CFF', 'GS', 'RR'] * 5,
    'Evaluation Time': [2.86, 33.4, 27.2] + [2.83, 26.3, 36.6] + [2.86, 26.7, 41.1] + [2.58, 24.0, 36.9] + [2.35, 21.7, 33.4]
}

fig = plt.figure()
sns.barplot(data = so_data, x = length_pair, y = 'Evaluation Time', hue = 'Approaches')
plt.legend(fontsize = 14)
plt.xlabel(length_pair, fontsize = 24)
plt.ylabel('Evaluation Time', fontsize = 24)
plt.savefig('time_so.pdf', bbox_inches = "tight")
fig.clear()
plt.close(fig = fig)