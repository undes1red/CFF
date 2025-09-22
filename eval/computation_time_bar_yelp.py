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
yelp_data = {
    length_pair: repeat(['(10, 25)', '(10, 30)', '(10, 35)', '(15, 35)', '(20, 35)'], 3),
    'Approaches': ['CFF', 'GS', 'RR'] * 5,
    'Evaluation Time': [1.81, 13.5, 17.0] + [2.01, 18.8, 17.6] + [2.16, 20.3, 22.1] + [2, 18.7, 20.5] + [1.87, 17.2, 18.9]
}

fig = plt.figure()
sns.barplot(data = yelp_data, x = length_pair, y = 'Evaluation Time', hue = 'Approaches')
plt.legend(fontsize = 14)
plt.xlabel(length_pair, fontsize = 24)
plt.ylabel('Evaluation Time', fontsize = 24)
plt.savefig('time_yelp.pdf', bbox_inches = "tight")
fig.clear()
plt.close(fig = fig)