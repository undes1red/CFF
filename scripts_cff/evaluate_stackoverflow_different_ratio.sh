mtpp_backend=fenn
dataset=stackoverflow
lr=0.001
x=15
h=50

python3 ../start.py ehd_plot \
        --seed 46814 \
        --model_name ehd_perplexity_hlhd \
        --model_config $dataset/ehd_${mtpp_backend}1.yml \
        --lr $lr \
        --used_batch_size 128 \
        --n_training_steps 100000 \
        --dataset_name ${dataset}_${x}_${h} \
        --dataloader_name generic \
        --figure_count 10 \
        --test  \
        --plot_type removed_events \
        --dataloader_config $dataset/plot.yml \
        --used_model_name $mtpp_backend \
        --used_model_config $dataset/$mtpp_backend.yml \
        --used_dataloader_config ${mtpp_backend}_dl.yml \
        --resolution 200 \
        --cuda \
        --n_worker 4 \
        --task_name lsp_and_lrp_value

python3 ../start.py ehd_plot \
        --seed 46814 \
        --model_name ehd_perplexity_hlhd \
        --model_config $dataset/ehd_${mtpp_backend}2.yml \
        --lr $lr \
        --used_batch_size 128 \
        --n_training_steps 100000 \
        --dataset_name ${dataset}_${x}_${h} \
        --dataloader_name generic \
        --figure_count 10 \
        --test  \
        --plot_type removed_events \
        --dataloader_config $dataset/plot.yml \
        --used_model_name $mtpp_backend \
        --used_model_config $dataset/$mtpp_backend.yml \
        --used_dataloader_config ${mtpp_backend}_dl.yml \
        --resolution 200 \
        --cuda \
        --n_worker 4 \
        --task_name lsp_and_lrp_value

python3 ../start.py ehd_plot \
        --seed 46814 \
        --model_name ehd_perplexity_hlhd \
        --model_config $dataset/ehd_${mtpp_backend}3.yml \
        --lr $lr \
        --used_batch_size 128 \
        --n_training_steps 100000 \
        --dataset_name ${dataset}_${x}_${h} \
        --dataloader_name generic \
        --figure_count 10 \
        --test  \
        --plot_type removed_events \
        --dataloader_config $dataset/plot.yml \
        --used_model_name $mtpp_backend \
        --used_model_config $dataset/$mtpp_backend.yml \
        --used_dataloader_config ${mtpp_backend}_dl.yml \
        --resolution 200 \
        --cuda \
        --n_worker 4 \
        --task_name lsp_and_lrp_value

python3 ../start.py ehd_plot \
        --seed 46814 \
        --model_name ehd_perplexity_hlhd \
        --model_config $dataset/ehd_${mtpp_backend}4.yml \
        --lr $lr \
        --used_batch_size 128 \
        --n_training_steps 100000 \
        --dataset_name ${dataset}_${x}_${h} \
        --dataloader_name generic \
        --figure_count 10 \
        --test  \
        --plot_type removed_events \
        --dataloader_config $dataset/plot.yml \
        --used_model_name $mtpp_backend \
        --used_model_config $dataset/$mtpp_backend.yml \
        --used_dataloader_config ${mtpp_backend}_dl.yml \
        --resolution 200 \
        --cuda \
        --n_worker 4 \
        --task_name lsp_and_lrp_value

python3 ../start.py ehd_plot \
        --seed 46814 \
        --model_name ehd_perplexity_hlhd \
        --model_config $dataset/ehd_${mtpp_backend}5.yml \
        --lr $lr \
        --used_batch_size 128 \
        --n_training_steps 100000 \
        --dataset_name ${dataset}_${x}_${h} \
        --dataloader_name generic \
        --figure_count 10 \
        --test  \
        --plot_type removed_events \
        --dataloader_config $dataset/plot.yml \
        --used_model_name $mtpp_backend \
        --used_model_config $dataset/$mtpp_backend.yml \
        --used_dataloader_config ${mtpp_backend}_dl.yml \
        --resolution 200 \
        --cuda \
        --n_worker 4 \
        --task_name lsp_and_lrp_value

python3 ../start.py ehd_plot \
        --seed 46814 \
        --model_name ehd_perplexity_hlhd \
        --model_config $dataset/ehd_${mtpp_backend}6.yml \
        --lr $lr \
        --used_batch_size 128 \
        --n_training_steps 100000 \
        --dataset_name ${dataset}_${x}_${h} \
        --dataloader_name generic \
        --figure_count 10 \
        --test  \
        --plot_type removed_events \
        --dataloader_config $dataset/plot.yml \
        --used_model_name $mtpp_backend \
        --used_model_config $dataset/$mtpp_backend.yml \
        --used_dataloader_config ${mtpp_backend}_dl.yml \
        --resolution 200 \
        --cuda \
        --n_worker 4 \
        --task_name lsp_and_lrp_value

python3 ../start.py ehd_plot \
        --seed 46814 \
        --model_name ehd_perplexity_hlhd \
        --model_config $dataset/ehd_${mtpp_backend}7.yml \
        --lr $lr \
        --used_batch_size 128 \
        --n_training_steps 100000 \
        --dataset_name ${dataset}_${x}_${h} \
        --dataloader_name generic \
        --figure_count 10 \
        --test  \
        --plot_type removed_events \
        --dataloader_config $dataset/plot.yml \
        --used_model_name $mtpp_backend \
        --used_model_config $dataset/$mtpp_backend.yml \
        --used_dataloader_config ${mtpp_backend}_dl.yml \
        --resolution 200 \
        --cuda \
        --n_worker 4 \
        --task_name lsp_and_lrp_value

python3 ../start.py ehd_plot \
        --seed 46814 \
        --model_name ehd_perplexity_hlhd \
        --model_config $dataset/ehd_${mtpp_backend}8.yml \
        --lr $lr \
        --used_batch_size 128 \
        --n_training_steps 100000 \
        --dataset_name ${dataset}_${x}_${h} \
        --dataloader_name generic \
        --figure_count 10 \
        --test  \
        --plot_type removed_events \
        --dataloader_config $dataset/plot.yml \
        --used_model_name $mtpp_backend \
        --used_model_config $dataset/$mtpp_backend.yml \
        --used_dataloader_config ${mtpp_backend}_dl.yml \
        --resolution 200 \
        --cuda \
        --n_worker 4 \
        --task_name lsp_and_lrp_value