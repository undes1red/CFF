# parameter sets of model fenn

realworld_training_hyperparameter_list = {
    "file_name": "start.py",
    "single": [
        "--no_seed",
        "--dataloader_name", "generic",
        "--model_name", "fenn",
        "--lr", "0.002",
        "--save_mode", "best",
        "--lr_sched",
        "--op_name", "AdamW",
        "--optim_config", "optimizer.yml",
        "--n_cycles", "0.5"
    ],
    'index':
    {
        'multiple':[
            "--dataset_name", ["stackoverflow", "retweet", "yelp"],
            "--dataloader_config", ["stackoverflow/fenn_dl.yml", "retweet/fenn_dl.yml", "yelp/fenn_dl.yml"],
            "--model_config", ["stackoverflow/fenn.yml", "retweet/fenn.yml", "yelp/fenn.yml"],
            "--n_training_steps", ["200000", "400000", "200000"],
            "--n_evaluation_steps", ["2000", "4000", "4000"],
            "--n_report_steps", ["2000", "4000", "4000"],
            "-tb", ["32", "32", "32"],
            "-eb", ["32", "32", "32"],
            "--n_warmup_steps", ["40000", "80000", "40000"],
        ]
    }
}

realworld_plot_hyperparameter_list = {
    "file_name": "start.py",
    "single": [
        "--seed", "32",
        "--model_name", "fenn",
        "--lr", "0.002",
        "--dataloader_name", "generic",
        "--figure_count", "1",
        "--test",
        "--used_dataloader_config", "fenn_dl.yml",
        "--resolution", "200",
    ],
    'index': {
        'multiple':[
            "--dataset_name", ["stackoverflow", "retweet", "yelp"],
            "--model_config", ["stackoverflow/fenn.yml", "retweet/fenn.yml", "yelp/fenn.yml"],
            "--n_training_steps", ["200000", "400000", "200000"],
            "--dataloader_config", ["stackoverflow/plot.yml", "retweet/plot.yml", "yelp/plot.yml"],
            "--used_batch_size", ["32", "32", "32"],
        ]
    },
    "counting": {
        'index':{
            'multiple':[
                "--plot_type", ["intensity", "probability", "debug", "debug", "debug"],
                "--task_name", ['graph', 'graph', 'graph', 'mae_and_f1', 'mae_e_and_f1']
            ]
        }
    }
}

training_hyperparameter = {
    'real': realworld_training_hyperparameter_list,
}

plot_hyperparameter = {
    'real': realworld_plot_hyperparameter_list,
}