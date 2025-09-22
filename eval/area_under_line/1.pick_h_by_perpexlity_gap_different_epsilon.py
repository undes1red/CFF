import numpy as np
import matplotlib.pyplot as plt
import math
import pickle as pkl
import os
import bz2
import time
from multiprocessing import Pool


plt.rcParams.update({
    'font.size': 18,
    'figure.figsize': (2, 2),
    'text.usetex': True,
    'mathtext.fontset': 'cm',
    'font.family': 'STIXGeneral',
    'text.latex.preamble': r"\usepackage{amsmath, times}"
})

root_path = '/home/undesired/coderepo/result_postprocess/plot_ehd'
task_name = 'area_under_line'
# figures_output_dir = 'figures'
text_output_dir = 'text'
# process = os.cpu_count()
process = 3

# models = ['reg_greedy', 'random', 'ehd_hlhd']
# models = ['greedy', 'random', 'ehd_no_reverse', 'ehd_hlhd', 'reg_greedy']
# datasets = ['stackoverflow1', 'yelp1', 'retweet1']
# datasets = ['yelp3',]
# datasets = ['retweet1', 'retweet2', 'yelp1', 'yelp2', 'yelp3', 'stackoverflow1', 'stackoverflow2']
model = 'ehd_hlhd'
dataset = 'stackoverflow'
seq_x, seq_h = 15, 50
dict_ratio = {
    '0': (0.5, 0.9),
    '1': (0.6, 0.9),
    '2': (0.4, 0.9),
    '3': (0.3, 0.9),
    '4': (0.5, 0.8),
    '5': (0.5, 1.0),
    '6': (0.5, 0.7),
    '7': (0.01, 0.9),
    '8': (0.5, 0.51),
}


def compute_h_d(model, selected_dataset, selected_pairs, idx, threshold_hd, threshold_hl):
    _, seq_h = selected_pairs
    
    pkls_path = os.path.join(root_path, task_name, 'ehd_hlhd_different_ratio', idx)
    #                          '_'.join(map(str, [*selected_pairs, threshold_hd, threshold_hl])))
    # specific_figure_path = os.path.join(root_path, task_name, model, figures_output_dir, selected_dataset, '_'.join(map(str, selected_pairs)))
    specific_text_path = os.path.join(root_path, task_name, 'ehd_hlhd_different_ratio', idx)
    
    # if not os.path.exists(specific_figure_path):
    #     os.makedirs(specific_figure_path)
    
    if not os.path.exists(specific_text_path):
        os.makedirs(specific_text_path)
    
    f_model_dpp_data = bz2.open(os.path.join(pkls_path, 'test_dppl_selection_of_model.pkl.bz2'), 'rb')
    data = pkl.load(f_model_dpp_data)
    f_model_dpp_data.close()
    
    best_l_sp = data['best_l_sp']
    best_l_rp = data['best_l_rp']
    max_gap = data['max_gap']

    best_l_sp = np.array(best_l_sp)
    best_l_rp = np.array(best_l_rp)
    max_gap = np.array(max_gap)

    best_l_sp = np.flip(best_l_sp, axis = -1)
    best_l_rp = np.flip(best_l_rp, axis = -1)
    max_gap = np.flip(max_gap, axis = -1)

    assert best_l_sp.shape[0] == best_l_rp.shape[0] == max_gap.shape[0], f'{best_l_sp.shape[0]}, {best_l_rp.shape[0]}, {max_gap.shape[0]}'
    dataset_size = best_l_sp.shape[0]
    print(f'Dataset Name: {selected_dataset}, Dataset size: {dataset_size}., threshold: {(threshold_hd, threshold_hl)}.')
            
    row, column = np.where(best_l_rp < math.log(threshold_hl))
    row_h_d, column_h_d = np.where(best_l_sp > math.log(threshold_hd))
    length_of_h_d = []
    for seq_idx in range(dataset_size):
        picked_data = column[row == seq_idx]
        if len(picked_data) == 0:
            length_of_h_d.append(seq_h)
        else:
            length_of_h_d.append(np.min(picked_data))

    length_of_h_d_by_h_d = []
    for seq_idx in range(dataset_size):
        picked_data = column_h_d[row_h_d == seq_idx]
        if len(picked_data) == 0:
            length_of_h_d_by_h_d.append(seq_h)
        else:
            length_of_h_d_by_h_d.append(np.min(picked_data))
            
    # If some sequences never reaches the threshold, they might be missing in length_of_h_d, making it shorter than the length of the dataset.
    # We pad length_of_h_d so it always has the same length as the dataset.
    # if len(length_of_h_d) < dataset_size:
    #     padding_list = [seq_h] * (dataset_size - len(length_of_h_d))
    #     length_of_h_d.extend(padding_list)
    length_of_h_d = np.stack([length_of_h_d, length_of_h_d_by_h_d], axis = 0).max(axis = 0)
            
    mean_length_of_h_d = np.mean(length_of_h_d)
    std_length_of_h_d = np.std(length_of_h_d)
    # tuned_best_l_sp = best_l_sp - np.expand_dims(best_l_sp[:, 0], axis = -1)
    # area_under_l_sp = np.trapz(tuned_best_l_sp, dx = 0.1)
    # mean_area_under_l_sp = area_under_l_sp.mean()
    # std_area_under_l_sp = area_under_l_sp.std()
    
    # tuned_best_l_rp = best_l_rp - np.expand_dims(best_l_rp[:, -1], axis = -1)
    # area_under_l_rp = np.trapz(tuned_best_l_rp, dx = 0.1)
    # mean_area_under_l_rp = area_under_l_rp.mean()
    # std_area_under_l_rp = area_under_l_rp.std()

    # tuned_max_gap = max_gap - np.expand_dims(max_gap[:, 0], axis = -1)
    # area_under_max_gap = np.trapz(tuned_max_gap, dx = 0.1)
    # mean_area_under_max_gap = area_under_max_gap.mean()
    # std_area_under_max_gap = area_under_max_gap.std()
    
    f_open = open(os.path.join(specific_text_path, 'picked_length.txt'), 'w')
    f_open.write(f'epsilon_d: {threshold_hd}, epsilon_l: {threshold_hl}\n')
    f_open.write(f'The length of distilled_history: {mean_length_of_h_d}±{2 * std_length_of_h_d}. We record 2σ. The model performs better as the length decreases.\n')
    f_open.close()
    
    print(f'Task Finished.')

    return 0

arguments = []
print(f'Selected Model: {model}.')
if not os.path.exists(os.path.join(root_path, task_name, model, text_output_dir)):
    os.makedirs(os.path.join(root_path, task_name, model, text_output_dir))
    
for idx, each_ratio in dict_ratio.items():
    arguments.append((model, dataset, (seq_x, seq_h), idx, each_ratio[1], each_ratio[0]))

with Pool(processes = process) as pool:
    pool.starmap(compute_h_d, arguments)
# compute_h_d(*arguments[0])