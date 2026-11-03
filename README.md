# HexHeaderBERT

A BERT-style pre-trained model for network traffic analysis. HexHeaderBERT treats raw packet bytes (hexadecimal header fields) as a "language": packet bytes are tokenized into fixed-length hex n-grams, a Transformer encoder is pre-trained with a Masked Language Modeling (MLM) objective on large-scale unlabeled traffic, and the pre-trained representations are then fine-tuned for downstream tasks such as traffic / application classification.

## Overview

```
Raw PCAP files
      |
      v
[1] Flow grouping  --------  category / flow name / flow
      |
      v
[2] Feature extraction  ----  vocab_gen/extractIpTcp.py
      |
      v
[3] Vocabulary building  ---  vocab_gen/vocab_gen_all.py   (hex n-gram vocab)
      |
      v
[4] Pre-training (MLM)  ----  pre-training/pretrain.py     (Transformer encoder)
      |
      v
[5] Fine-tuning  -----------  fine-tuning/run_classifier_nofeature.py
      |
      v
Traffic classification
```

- **Traffic-as-text**: packet header bytes are represented as hexadecimal strings and split into 4-character n-grams, which serve as the model vocabulary.
- **Unsupervised pre-training**: the bidirectional Transformer learns protocol-level and flow-level byte patterns from unlabeled traffic via masked language modeling, without any manual feature engineering.
- **Task-agnostic fine-tuning**: the pre-trained encoder can be fine-tuned on labeled datasets for downstream classification tasks.

## Repository structure

```
hexheaderbert/
├── vocab_gen/
│   ├── extractIpTcp.py          # feature extraction from raw packets
│   └── vocab_gen_all.py         # build the hex n-gram vocabulary
├── pre-training/
│   ├── preprocess.py            # build the pre-training dataset
│   └── pretrain.py              # MLM pre-training entry point
├── fine-data/
│   ├── get_finedata.py          # extract JSON files for fine-tuning
│   └── get_finetsv.py           # generate TSV train/dev/test files
├── fine-tuning/
│   └── run_classifier_nofeature.py  # fine-tuning entry point
└── models/bert/
    └── base_config_packets.json # model configuration
```

## Usage

### 1. Processing the raw dataset

Group the PCAP files into flows and organise the directory using the format:

```
<category name>/<flow name>/<flow files>
```

### 2. Pre-training

**Step 1 — Feature extraction**

```bash
python3 vocab_gen/extractIpTcp.py
```

**Step 2 — Generate the vocabulary list**

```bash
python3 vocab_gen/vocab_gen_all.py
```

This produces the hex n-gram vocabulary file `vocab_gen/vocab_packet_4chars_all.txt`.

**Step 3 — Generate the pre-training dataset**

```bash
python3 pre-training/preprocess.py
```

**Step 4 — Start pre-training**

```bash
python3 pre-training/pretrain.py --dataset_path pre-training/dataset/dataset.pt \
                        --vocab_path vocab_gen/vocab_packet_4chars_all.txt \
                        --output_model_path pre-training/pre-training-model/model_packet_dataset0_test.bin \
                        --world_size 3 --gpu_ranks 0 1 2 --master_ip tcp://localhost:12345 \
                        --total_steps 120000 --save_checkpoint_steps 5000 --batch_size 64 \
                        --embedding word_pos_seg --encoder transformer --mask fully_visible \
                        --target bertpackets
```

The pre-trained checkpoints are saved under `pre-training/pre-training-model/`.

### 3. Fine-tuning

**Step 1 — Extract the JSON file**

```bash
python3 fine-data/get_finedata.py
```

**Step 2 — Generate TSV training data**

```bash
python3 fine-data/get_finetsv.py
```

**Step 3 — Start fine-tuning**

```bash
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

## Notes

- Pre-training supports multi-GPU training via `--world_size` / `--gpu_ranks` (the example above uses 3 GPUs).
- `--seq_length 401` controls the maximum input length (in hex n-gram tokens) during fine-tuning.
- The vocabulary file `vocab_packet_4chars_all.txt` must be consistent between pre-training and fine-tuning.

## Acknowledgements

This code is based on [ET-BERT](https://github.com/linwhitehat/ET-BERT) and [UER-py](https://github.com/dbiir/UER-py). Many thanks to the authors.