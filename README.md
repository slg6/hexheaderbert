# Processing the raw dataset
1. Group PCAP files into flows: organise the document structure using the format ‘category name–flow name–flow’

# Pre-training
1. vocab_gen/extractIpTcp.py  Feature extraction

2. vocab_gen/vocab_gen_all.py Generate a vocabulary list

3. pre-training/preprocess.py  Generate dataset

4. pre-training/pretrain.py  Start pre-training

   ```python
   python3 pre-training/pretrain.py --dataset_path pre-training/dataset/dataset.pt \
                        --vocab_path vocab_gen/vocab_packet_4chars_all.txt \
                        --output_model_path pre-training/pre-training-model/model_packet_dataset0_test.bin \
                        --world_size 3 --gpu_ranks 0 1 2 --master_ip tcp://localhost:12345 \
                        --total_steps 120000 --save_checkpoint_steps 5000 --batch_size 64 \
                        --embedding word_pos_seg --encoder transformer --mask fully_visible \
                        --target bertpackets
   ```

   

# Fine-tuning
1. fine-data/get_finedata.py  Extract the JSON file

2. fine-data/get_finetsv.py     Generate TSV training data

3. fine-tuning/run_classifier_nofeature.py  Start fine-tuning

   ```python
   python3 fine-tuning/run_classifier_nofeature.py --vocab_path vocab_gen/vocab_packet_4chars_all.txt \
       			--train_path tsv_path/train_500_dataset.tsv \
       			--dev_path tsv_path/valid_500_dataset.tsv \
       			--test_path tsv_path/test_500_dataset.tsv \
       			--pretrained_model_path pre-training/pre-training-model/model_packet_dataset0_test.bin-12000 \
       			--epochs_num 100 \
       			--earlystop 10 \
       			--batch_size 32  \
       			--embedding word_pos_seg  \
       			--encoder transformer  \
                   --mask fully_visible  \
                   --seq_length 401  \
                   --learning_rate 6e-5  \
                   --report_steps 1000  \
                   --config_path models/bert/base_config_packets.json  \
   ```


Note: this code is based on [ET_BERT](https://github.com/linwhitehat/ET-BERT) and [UER-py](https://github.com/dbiir/UER-py). Many thanks to the authors.
