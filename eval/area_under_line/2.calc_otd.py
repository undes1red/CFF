import numpy as np
import torch
import pickle as pkl
import os
import bz2
import numbers
from multiprocessing import Pool
import gc

root_path = '/home/undesired/coderepo/result_postprocess/plot_ehd/'
task_name = 'area_under_line'
figures_output_dir = 'figures'
text_output_dir = 'text'

# stackoverflow
# add_remove_event_cost = 1.0
# move_event_cost = 1.0
# datasets = ['stackoverflow1',]

# yelp
add_remove_event_cost = 1.0
move_event_cost = 1.0
datasets = ['yelp2']

# so & yelp
# add_remove_event_cost = 1.0
# move_event_cost = 1.0
# datasets = ['stackoverflow1', 'yelp1']

# retweet
# add_remove_event_cost = 1.0
# move_event_cost = 1.0
# datasets = ['retweet2']


average = 'micro'
process = os.cpu_count()
# print(f'We use {process} CPUs.')
process = 3


# models = ['greedy', 'reg_greedy', 'random', 'ehd_hlhd', 'ehd_no_reverse',]
# models = ['greedy', 'random', 'ehd_no_reverse', 'ehd_hlhd', 'reg_greedy']

# datasets = ['stackoverflow1', 'yelp1']
# datasets = ['retweet1']
# datasets = ['retweet1', 'yelp1', 'stackoverflow1']


available_seq_x_and_seq_h_for_each_dataset = {
    'stackoverflow1': [[(15, 40), (15, 45), (15, 50), (20, 50), (25, 50)], 22],
    'stackoverflow2': [[(15, 40), (15, 45), (15, 50), (20, 50), (25, 50)], 22],

    'retweet1': [[(10, 25), (10, 30), (10, 35), (15, 35), (20, 35)], 3],
    'retweet2': [[(10, 25), (10, 30), (10, 35), (15, 35), (20, 35)], 3],

    'yelp1': [[(10, 25), (10, 30), (10, 35), (15, 35), (20, 35)], 3],
    'yelp2': [[(10, 25), (10, 30), (10, 35), (15, 35), (20, 35)], 3],
}


def otd(pred_event_seq, pred_time_seq, true_event_seq, true_time_seq, \
        num_events, add_remove_event_cost = 1.0, move_event_cost = 1.0, average = 'macro'):
    if isinstance(add_remove_event_cost, numbers.Number):
        return otd_add_remove_event_cost_number(pred_event_seq, pred_time_seq, true_event_seq, true_time_seq, \
                                                num_events, add_remove_event_cost, move_event_cost, average)
    else:
        return otd_add_remove_event_cost_list(pred_event_seq, pred_time_seq, true_event_seq, true_time_seq, \
                                              num_events, add_remove_event_cost, move_event_cost, average)
    

def otd_add_remove_event_cost_list(pred_event_seq, pred_time_seq, true_event_seq, true_time_seq, \
                                   num_events, add_remove_event_cost, move_event_cost, average):
    
    if pred_event_seq is None and true_event_seq is None:
        pairs, cost_of_moving = find_alignment_mc(pred_time_seq, true_time_seq, del_cost = add_remove_event_cost, trans_cost = move_event_cost)
        
        otds = []
        for pair, cost_of_moving_, add_remove_event_cost_ in zip(pairs, cost_of_moving, add_remove_event_cost):
            # number_of_moved_events = len(pred_time_seq) + len(true_time_seq) - 2 * len(pair)
            # otds.append((cost_of_moving_ + number_of_moved_events * add_remove_event_cost_) / len(true_time_seq))
            otds.append(cost_of_moving_ / len(true_time_seq))
        
        return np.stack(otds)
    
    assert len(pred_event_seq) == len(pred_time_seq), 'The predicted event sequence and time sequence have a different length. Something is definitely wrong.'
    assert len(true_event_seq) == len(true_time_seq), 'The true event sequence and time sequence have a different length. Something is definitely wrong.'
    
    assert (np.diff(pred_time_seq) >= 0).all(), f'The pred_time_seq must contain absolute timestamps! Diff value: {np.diff(pred_time_seq)}.'
    assert (np.diff(true_time_seq) >= 0).all(), f'The true_time_seq must contain absolute timestamps! Diff value: {np.diff(pred_time_seq)}.'
    
    otd_foreach_mark = [0] * num_events
    number_of_events_foreach_mark = [0] * num_events
    for mark_idx in range(num_events):
        selected_pred_time_seq = pred_time_seq[pred_event_seq == mark_idx]
        selected_true_time_seq = true_time_seq[true_event_seq == mark_idx]
        pairs, cost_of_moving = find_alignment_mc(selected_pred_time_seq, selected_true_time_seq, del_cost = add_remove_event_cost, trans_cost = move_event_cost)
        
        otds_for_one_mark = []
        for pair, cost_of_moving_, add_remove_event_cost_ in zip(pairs, cost_of_moving, add_remove_event_cost):
            # number_of_moved_events = len(selected_pred_time_seq) + len(selected_true_time_seq) - 2 * len(pair)
            # otds_for_one_mark.append((cost_of_moving_ + number_of_moved_events * add_remove_event_cost_))
            otds_for_one_mark.append(cost_of_moving_)
        
        otd_foreach_mark[mark_idx] = otds_for_one_mark
        number_of_events_foreach_mark[mark_idx] = len(selected_true_time_seq)
    
    if average == 'macro':
        otd = np.array(otd_foreach_mark) / np.expand_dims(number_of_events_foreach_mark, -1)
        otd = np.ma.masked_invalid(otd).mean(axis = 0)
    elif average == 'micro':
        otd = np.sum(otd_foreach_mark, axis = 0) / np.sum(number_of_events_foreach_mark)
    elif average == 'none':
        otd = np.sum(otd_foreach_mark, axis = 0)
    else:
        raise Exception('Average parameter not understood. Expected values are "micro", "macro", and "none".')
    
    return otd


def otd_add_remove_event_cost_number(pred_event_seq, pred_time_seq, true_event_seq, true_time_seq, \
                                     num_events, add_remove_event_cost, move_event_cost, average):
    add_remove_event_cost = [add_remove_event_cost, ] 
    
    if pred_event_seq is None and true_event_seq is None:
        pairs, cost_of_moving = find_alignment_mc(pred_time_seq, true_time_seq, del_cost = add_remove_event_cost, trans_cost = move_event_cost)
        # number_of_moved_events = len(pred_time_seq) + len(true_time_seq) - 2 * len(pairs[0])
        # otd = (cost_of_moving[0] + number_of_moved_events * add_remove_event_cost[0]) / len(true_time_seq)
        otd = cost_of_moving[0] / len(true_time_seq)

        return otd
    
    assert len(pred_event_seq) == len(pred_time_seq), 'The predicted event sequence and time sequence have different lengths. Something is definitely wrong.'
    assert len(true_event_seq) == len(true_time_seq), 'The true event sequence and time sequence have different lengths. Something is definitely wrong.'
    
    assert (np.diff(pred_time_seq) >= 0).all(), f'The pred_time_seq must contain absolute timestamps! Got: {np.diff(pred_time_seq)}'
    assert (np.diff(true_time_seq) >= 0).all(), 'The true_time_seq must contain absolute timestamps!'
    
    otd_foreach_mark = [0] * num_events
    number_of_events_foreach_mark = [0] * num_events
    for mark_idx in range(num_events):
        selected_pred_time_seq = pred_time_seq[pred_event_seq == mark_idx]
        selected_true_time_seq = true_time_seq[true_event_seq == mark_idx]
        pairs, cost_of_moving = find_alignment_mc(selected_pred_time_seq, selected_true_time_seq, del_cost = add_remove_event_cost, trans_cost = move_event_cost)
        # number_of_moved_events = len(selected_pred_time_seq) + len(selected_true_time_seq) - 2 * len(pairs[0])
        # otd_seq = cost_of_moving + number_of_moved_events * add_remove_event_cost[0]
        
        otd_foreach_mark[mark_idx] = cost_of_moving
        number_of_events_foreach_mark[mark_idx] = len(selected_true_time_seq)
    
    if average == 'macro':
        otd = [otd_one_mark / number_of_events_one_mark for (otd_one_mark ,number_of_events_one_mark) in zip(otd_foreach_mark, number_of_events_foreach_mark)]
        otd = np.ma.masked_invalid(otd).mean()
    elif average == 'micro':
        otd = np.sum(otd_foreach_mark) / np.sum(number_of_events_foreach_mark)
    elif average == 'none':
        otd = np.sum(otd_foreach_mark, axis = 0)
    else:
        raise Exception('Average parameter not understood. Expected values are "micro", "macro", and "none".')
    
    return otd.item()


def find_alignment_mc(seq1, seq2, del_cost, trans_cost):
    """
    We use dynamic programming to find the best alignments between two seqs.
    ``nc'' means that this functions support a series of del_cost values.
    Note: Not support multiple types.
    :param np.ndarray seq1: Time stamps of seq #1.
    :param np.ndarray seq2: Time stamps of seq #2.
    :param np.ndarray del_cost: A series of delete cost.
    :param float trans_cost: Transportation cost per unit length.
    :return: Alignment list and minimum distances for all the del_cost values.
    """
    n_cost = len(del_cost)
    n1 = len(seq1)
    n2 = len(seq2)
    # shape=[n2, n1]
    trans_mask = np.abs(seq2.repeat(n1).reshape(n2, n1) - seq1) * trans_cost
    # shape=[n1+1, n1+1]
    del_mask = np.arange(n1 + 2, dtype=np.float32) \
                 .repeat(n1 + 1).reshape(n1 + 2, n1 + 1) \
                 .T.reshape(-1)[:(n1 + 1) ** 2].reshape(n1 + 1, n1 + 1) - 1
    del_mask[np.tril_indices(n1 + 1, -1)] = float('inf')
    # shape=[n1+1, n1+1, n_cost]
    del_mask = del_mask.repeat(n_cost).reshape(n1 + 1, n1 + 1, n_cost) * del_cost
    # shape=[n1+1, n1+1, n_cost]
    del_mask = del_mask.transpose([1, 0, 2]).copy()
    # shape=[n1+1, n_cost]
    overhead = np.empty(shape=[n1 + 1, n_cost], dtype=np.float32)
    overhead.fill(float('inf'))
    overhead[0, :] = 0.0
    # shape=[n2, n1+1, n_cost]
    back_pointers = np.empty(shape=[n2, n1 + 1, n_cost], dtype=np.int32)
    for n2_idx in range(n2):
        # shape=[n1+1, n1+1, n_cost]
        add_mask = del_mask.copy()
        add_mask[1:, :, :] += np.outer(trans_mask[n2_idx],
                                       np.ones(shape=[(n1 + 1) * n_cost],
                                               dtype=np.float32)).reshape(n1, n1 + 1, n_cost)
        add_mask[np.arange(n1 + 1), np.arange(n1 + 1), :] = del_cost
        # shape=[n1+1, n1+1, n_cost]
        cost_mat = overhead + add_mask
        # shape=[n1+1, n_cost]
        choices = np.argmin(cost_mat, axis=1)
        back_pointers[n2_idx] = choices
        overhead = cost_mat.min(axis=1)
    overhead += np.outer(np.arange(n1, -1, -1, dtype=np.float32), np.ones(shape=[n_cost])) * del_cost
    # shape=[n_cost]
    curr_choice = np.argmin(overhead, axis=0)
    # shape=[n_cost]
    min_distance = overhead.min(axis=0)
    best_route = [curr_choice]
    # shape=[n1+1, n_cost]
    for choice_list in back_pointers[::-1]:
        # shape=[n_cost]
        curr_choice = choice_list[curr_choice, np.arange(n_cost)]
        best_route.append(curr_choice)
    # shape=[n2, n_cost]
    best_route = np.array(best_route)

    align_pairs = list()
    for cost_idx in range(n_cost):
        best_route_ = best_route[:, cost_idx]
        pairs = list()
        memo = -1
        for n2_idx_plus_1, choice_made in enumerate(best_route_[::-1]):
            if choice_made != memo:
                pairs.append([choice_made - 1, n2_idx_plus_1 - 1])
            memo = choice_made
        align_pairs.append(pairs[1:])

    return [align_pairs,  # len=n_cost
            min_distance  # shape=[n_cost]
            ]


def move_from_tensor_to_ndarray(*kwargs):
    def move_tensor(x):
        if torch.is_tensor(x):
            return x.detach().cpu().numpy()
        else:
            return x

    if len(kwargs) == 1:
        tmp_results = move_tensor(kwargs[0])
    else:
        tmp_results = []
        for object in kwargs:
            tmp_results.append(move_tensor(object))

    return tmp_results


def compute_otd(selected_dataset, selected_pairs, num_events):
    
    print(f'Handling {selected_dataset}. Selected pairs: {selected_pairs}.')
    seq_x, seq_h = selected_pairs
    
    pkls_path = os.path.join(root_path, task_name, 'pred', selected_dataset, '_'.join(map(str, selected_pairs)))
    '''
    specific_figure_path = os.path.join(root_path, task_name, model, figures_output_dir, selected_dataset, '_'.join(map(str, selected_pairs)))
    specific_text_path = os.path.join(root_path, task_name, model, text_output_dir, selected_dataset, '_'.join(map(str, selected_pairs)))
    
    if not os.path.exists(specific_figure_path):
        os.makedirs(specific_figure_path)
    
    if not os.path.exists(specific_text_path):
        os.makedirs(specific_text_path)
    '''
        
    f_model_dpp_data = bz2.open(os.path.join(pkls_path, 'test_pred.pkl.bz2'), 'rb')
    data = pkl.load(f_model_dpp_data)
    f_model_dpp_data.close()
    
    pred_using_full_history = data['pred_full']
    pred_using_history_d_from_model = data['pred_model']
    pred_using_history_d_from_gs = data['pred_gs']
    pred_using_history_d_from_rd = data['pred_rd']
    real_events = data['pred_real']

    del data
    gc.collect()

    assert len(pred_using_full_history) == len(pred_using_history_d_from_model) == len(pred_using_history_d_from_gs) == len(pred_using_history_d_from_rd) == len(real_events)
    dataset_size = len(pred_using_full_history)
    print(f'Dataset Name: {selected_dataset}, Dataset size: {dataset_size}.')
        
    full = []
    model = []
    gs = []
    rd = []
    
    for pred_using_full_history_per_seq, pred_using_history_d_from_model_per_seq, pred_using_history_d_from_gs_per_seq, pred_using_history_d_from_rd_per_seq, real_events_per_seq in \
        zip(pred_using_full_history, pred_using_history_d_from_model, pred_using_history_d_from_gs, pred_using_history_d_from_rd, real_events):
            
        real_events_time, real_events_mark = move_from_tensor_to_ndarray(*real_events_per_seq)
        real_events_time = real_events_time.cumsum()
        
        # Full History.
        pred_using_full_history_per_seq_time, pred_using_full_history_per_seq_mark = move_from_tensor_to_ndarray(*pred_using_full_history_per_seq)
        pred_using_full_history_per_seq_time = pred_using_full_history_per_seq_time.cumsum()
        otd_between_pred_full_history_to_real = \
            otd(pred_using_full_history_per_seq_mark, pred_using_full_history_per_seq_time, \
                real_events_mark, real_events_time, 
                num_events, add_remove_event_cost = add_remove_event_cost, move_event_cost = move_event_cost, average = average)
        full.append(otd_between_pred_full_history_to_real)
        
        # Distilled History by the model.
        pred_using_history_d_from_model_per_seq_time, pred_using_history_d_from_model_per_seq_mark = move_from_tensor_to_ndarray(*pred_using_history_d_from_model_per_seq)
        pred_using_history_d_from_model_per_seq_time = pred_using_history_d_from_model_per_seq_time.cumsum()
        otd_between_pred_history_by_model_to_real = \
            otd(pred_using_history_d_from_model_per_seq_mark, pred_using_history_d_from_model_per_seq_time, \
                real_events_mark, real_events_time, 
                num_events, add_remove_event_cost = add_remove_event_cost, move_event_cost = move_event_cost, average = average)
        model.append(otd_between_pred_history_by_model_to_real)
        
        # Distilled History by GS.
        pred_using_history_d_from_gs_per_seq_time, pred_using_history_d_from_gs_per_seq_mark = move_from_tensor_to_ndarray(*pred_using_history_d_from_gs_per_seq)
        pred_using_history_d_from_gs_per_seq_time = pred_using_history_d_from_gs_per_seq_time.cumsum()
        otd_between_pred_history_by_gs_to_real = \
            otd(pred_using_history_d_from_gs_per_seq_mark, pred_using_history_d_from_gs_per_seq_time, \
                real_events_mark, real_events_time, 
                num_events, add_remove_event_cost = add_remove_event_cost, move_event_cost = move_event_cost, average = average)
        gs.append(otd_between_pred_history_by_gs_to_real)

        # Distilled History by RR.
        pred_using_history_d_from_rd_per_seq_time, pred_using_history_d_from_rd_per_seq_mark = move_from_tensor_to_ndarray(*pred_using_history_d_from_rd_per_seq)
        pred_using_history_d_from_rd_per_seq_time = pred_using_history_d_from_rd_per_seq_time.cumsum()
        otd_between_pred_history_by_rd_to_real = \
            otd(pred_using_history_d_from_rd_per_seq_mark, pred_using_history_d_from_rd_per_seq_time, \
                real_events_mark, real_events_time, 
                num_events, add_remove_event_cost = add_remove_event_cost, move_event_cost = move_event_cost, average = average)
        rd.append(otd_between_pred_history_by_rd_to_real)
    
    if isinstance(add_remove_event_cost, numbers.Number):
        full, model, gs, rd = np.mean(full), np.mean(model), np.mean(gs), np.mean(rd)
    else:
        full, model, gs, rd = np.mean(full, axis = 0), np.mean(model, axis = 0), np.mean(gs, axis = 0), np.mean(rd, axis = 0)
    
    f = open(os.path.join(pkls_path, 'otd.txt'), 'w')
    f.write(f'full: {full}\nmodel: {model}\ngs: {gs}\nrd: {rd}.')
    f.close()

arguments = []
for selected_dataset in datasets:
    available_seq_x_and_seq_h_pairs, num_events = available_seq_x_and_seq_h_for_each_dataset[selected_dataset]
    print(f'Selected Dataset: {selected_dataset}.')
    for selected_pairs in available_seq_x_and_seq_h_pairs:
        arguments.append((selected_dataset, selected_pairs, num_events))

with Pool(processes = process) as pool:
    pool.starmap(compute_otd, arguments)

# compute_otd(*arguments[0])