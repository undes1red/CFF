import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import math
import pickle as pkl
import os
import bz2
import seaborn as sns
from multiprocessing import Pool
import gc

plt.rcParams.update({
    'font.size': 16,
    'figure.figsize': (3, 1),
    'text.usetex': True,
    'mathtext.fontset': 'cm',
    'font.family': 'STIXGeneral',
    'text.latex.preamble': r"\usepackage{amsmath, times, bm}"
})

root_path = '/home/undesired/coderepo/result_postprocess/plot_ehd/'
task_name = 'area_under_line'
subtask_name = 'percentage'
figures_output_dir = 'figures'
text_output_dir = 'text'

process = os.cpu_count()
# print(f'We use {process} CPUs.')
process = 2


# models = ['greedy', 'reg_greedy', 'random', 'ehd_hlhd', 'ehd_no_reverse',]
# models = ['greedy', 'random', 'ehd_no_reverse', 'ehd_hlhd', 'reg_greedy']

# datasets = ['retweet', 'stackoverflow', 'yelp']
# datasets = ['yelp', 'stackoverflow']
datasets = ['retweet']
# datasets = ['retweet1', 'yelp1', 'stackoverflow1']

epsilons = {
    'counterfactual': [0.01, 0.3, 0.4, 0.5, 0.6],
    'factual': [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
}

dict_seq_h = {
    'retweet': 25,
    'stackoverflow': 50,
    'yelp': 25
}


def compute_percentage(selected_dataset, seq_h):
    percentage = {
        'factual': {'Threshold': [], 'Percentage': []}, 
        'counterfactual': {'Threshold': [], 'Percentage': []}
    }
    
    modes = ['factual', 'counterfactual']
    for mode in modes:
        thresholds = epsilons[mode]
        for threshold in thresholds:
            print(f'Handling evaluation results on {selected_dataset} when EHD is a {mode} problem. Threshold: {threshold}.')
            
            pkls_path = os.path.join(root_path, task_name, subtask_name, selected_dataset, mode, str(threshold))
                
            f_model_dpp_data = bz2.open(os.path.join(pkls_path, 'test_dppl_selection_of_model.pkl.bz2'), 'rb')
            data = pkl.load(f_model_dpp_data)
            f_model_dpp_data.close()
            
            best_l_sp = data['best_l_sp']
            best_l_rp = data['best_l_rp']
            max_gap = data['max_gap']
            
            del data
            gc.collect()
    
            best_l_sp = np.array(best_l_sp)
            best_l_rp = np.array(best_l_rp)
            max_gap = np.array(max_gap)
        
            best_l_sp = np.flip(best_l_sp, axis = -1)
            best_l_rp = np.flip(best_l_rp, axis = -1)
            max_gap = np.flip(max_gap, axis = -1)
        
            assert best_l_sp.shape[0] == best_l_rp.shape[0] == max_gap.shape[0], f'{best_l_sp.shape[0]}, {best_l_rp.shape[0]}, {max_gap.shape[0]}'
            dataset_size = best_l_sp.shape[0]
            print(f'Dataset Name: {selected_dataset}, Dataset size: {dataset_size}.')
            
            if mode == 'counterfactual':
                row, column = np.where(best_l_rp < math.log(threshold))
                # row_h_d, column_h_d = np.where(best_l_sp > math.log(0.9))
                quality_of_h_d = []
                quality_of_h_l = []
                selected_max_gap = []
                for seq_idx in range(dataset_size):
                    picked_data = column[row == seq_idx]
                    if len(picked_data) == 0:
                        quality_of_h_d.append(best_l_sp[seq_idx][seq_h])
                        quality_of_h_l.append(best_l_rp[seq_idx][seq_h])
                        selected_max_gap.append(max_gap[seq_idx][seq_h])
                    else:
                        quality_of_h_d.append(best_l_sp[seq_idx][np.min(picked_data)])
                        quality_of_h_l.append(best_l_rp[seq_idx][np.min(picked_data)])
                        selected_max_gap.append(max_gap[seq_idx][np.min(picked_data)])
            elif mode == 'factual':
                # row, column = np.where(best_l_rp < math.log(threshold))
                row, column = np.where(best_l_sp > math.log(threshold))
                quality_of_h_d = []
                quality_of_h_l = []
                selected_max_gap = []
                for seq_idx in range(dataset_size):
                    picked_data = column[row == seq_idx]
                    if len(picked_data) == 0:
                        quality_of_h_d.append(best_l_sp[seq_idx][seq_h])
                        quality_of_h_l.append(best_l_rp[seq_idx][seq_h])
                        selected_max_gap.append(max_gap[seq_idx][seq_h])
                    else:
                        quality_of_h_d.append(best_l_sp[seq_idx][np.min(picked_data)])
                        quality_of_h_l.append(best_l_rp[seq_idx][np.min(picked_data)])
                        selected_max_gap.append(max_gap[seq_idx][np.min(picked_data)])
    
            num_of_seq_bad = (np.array(quality_of_h_d) - np.array(quality_of_h_l) < 0).astype(int).sum()
            percentage[mode]['Percentage'].append(num_of_seq_bad / best_l_rp.shape[0] * 100)
            percentage[mode]['Threshold'].append(threshold)
    
    figure_path = os.path.join(root_path, task_name, subtask_name, selected_dataset)
    df_cf = pd.DataFrame.from_dict(percentage['counterfactual'])
    df_f = pd.DataFrame.from_dict(percentage['factual'])
    
    fig = plt.figure()    
    sns.lineplot(data = df_cf, x = 'Threshold', y = 'Percentage')
    plt.xlabel(r'\(\epsilon_l\)')
    plt.ylim(ymin = 0)
    plt.savefig(os.path.join(figure_path, f'cf_{selected_dataset}.pdf'), bbox_inches = "tight")
    fig.clear()
    plt.close(fig = fig)
    
    fig = plt.figure()    
    sns.lineplot(data = df_f, x = 'Threshold', y = 'Percentage')
    plt.xlabel(r'\(\epsilon_d\)')
    plt.ylim(ymin = 0)
    plt.savefig(os.path.join(figure_path, f'f_{selected_dataset}.pdf'), bbox_inches = "tight")
    fig.clear()
    plt.close(fig = fig)

    return 0


# selected_dataset, seq_h, mode, thresholds
arguments = []
for selected_dataset in datasets:
    arguments.append((selected_dataset, dict_seq_h[selected_dataset]))

with Pool(processes = process) as pool:
    results = pool.starmap(compute_percentage, arguments)


# compute_percentage(*arguments[0])


'''
    fig = plt.figure()
    sns.kdeplot(data = {r'\(\Delta_{\rho, d}\)': quality_of_h_d, r'\(\Delta_{\rho, l}\)': quality_of_h_l})
    plt.xlabel(r'\(\Delta_{\rho}\)')
    plt.savefig(os.path.join(f'quality_of_h_d.pdf'), bbox_inches = "tight")
    fig.clear()
    plt.close(fig = fig)

    fig = plt.figure()
    sns.kdeplot(data = dict_data['ehd_no_reverse'], label = 'CHD-MTPP w/o extension')
    sns.kdeplot(data = dict_data['ehd_hlhd'], label = 'CHD-MTPP')
    plt.legend(fontsize = 8)
    plt.xlabel(r'\(\Delta_{\rho}\)')
    plt.savefig(os.path.join(f'{selected_dataset}_{selected_pairs}_gap_distribution.pdf'), bbox_inches = "tight")
    fig.clear()
    plt.close(fig = fig)


    def forward(x):
        return np.log1p(x)
    
    def inverse(x):
        return np.expm1(x)

    fig = plt.figure()
    # sns.displot(data = dict_data, kind = 'ecdf', height = 2, aspect = 4,)
    sns.kdeplot(data = dict_h_d['ehd_hlhd'], label = 'Combination')
    sns.kdeplot(data = dict_h_d['ehd_no_reverse'], label = 'Counterfactual\nExplanation')
    sns.kdeplot(data = dict_h_d['abductive'], label = 'Factual\nExplanation')
    plt.legend(fontsize = 10)
    plt.xlabel(r'\(\log\mathrm{ppl}(p(\bm{x}|\mathcal{H}_d)) - \log\mathrm{ppl}(p(\bm{x}|\mathcal{H}_f))\)')
    plt.yscale('function', functions=(forward, inverse))
    plt.savefig(os.path.join(f'{selected_dataset}_{selected_pairs}_h_d_distribution.pdf'), bbox_inches = "tight")
    fig.clear()
    plt.close(fig = fig)

    fig = plt.figure()
    # sns.displot(data = dict_data, kind = 'ecdf', height = 2, aspect = 4,)
    sns.kdeplot(data = dict_h_l['ehd_hlhd'], label = 'Combination')
    sns.kdeplot(data = dict_h_l['ehd_no_reverse'], label = 'Counterfactual\nExplanation')
    sns.kdeplot(data = dict_h_d['abductive'], label = 'Factual\nExplanation')
    plt.legend(fontsize = 10)
    plt.xlabel(r'\(\log\mathrm{ppl}(p(\bm{x}|\mathcal{H}_l)) - \log\mathrm{ppl}(p(\bm{x}|\mathcal{H}_f))\)')
    plt.yscale('function', functions=(forward, inverse))
    plt.savefig(os.path.join(f'{selected_dataset}_{selected_pairs}_h_l_distribution.pdf'), bbox_inches = "tight")
    fig.clear()
    plt.close(fig = fig)

    fig = plt.figure()
    # sns.displot(data = dict_data, kind = 'ecdf', height = 2, aspect = 4,)
    sns.kdeplot(data = dict_data['ehd_hlhd'], label = 'Combination')
    sns.kdeplot(data = dict_data['ehd_no_reverse'], label = 'Counterfactual\nExplanation')
    sns.kdeplot(data = dict_h_d['abductive'], label = 'Factual\nExplanation')
    plt.legend(fontsize = 10)
    plt.xlabel(r'\(\log\mathrm{ppl}(p(\bm{x}|\mathcal{H}_l)) - \log\mathrm{ppl}(p(\bm{x}|\mathcal{H}_d))\)')
    plt.yscale('function', functions=(forward, inverse))
    plt.savefig(os.path.join(f'{selected_dataset}_{selected_pairs}_gap_distribution.pdf'), bbox_inches = "tight")
    fig.clear()
    plt.close(fig = fig)

    print(f'Task {model}_{selected_dataset}_{selected_pairs} finished.')

    return 0
'''