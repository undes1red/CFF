#!/bin/bash

model_name=fenn
gpu=0

python3 ../batch_task_worker.py \
        --procedure_name TPP \
        --script_type train \
        --dataset real \
        --model $model_name \
        --GPU $gpu