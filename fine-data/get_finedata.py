import os
os.chdir(os.path.expanduser("~/llmfortraffic/longtrafficformer/hexheaderbert"))
import sys
sys.path.append(os.getcwd())
from finetuning_data_gen import (
    generation_multiP, 
)
def main(dataset):
    pcap_path = os.path.expanduser(f"~/llmfortraffic/dataPcap_flow_/{dataset}")
    
    '''
    malware 477
    benign 3577
    all flows:  4054 2
    '''


    max_packets = 20
    enhance_factor = 1
    samples = 1000
    min_flow = 1
    traceMaxFlow = 1000

    generation_multiP(
        dataset_path=pcap_path,
        samples =samples,
        enhance_factor=enhance_factor,
        max_packets=max_packets,
        min_flow=min_flow,
        traceMaxFlow=traceMaxFlow
    )                             
    

if __name__ == "__main__":

    
    dataset_list = ["cipherspectrum_aes128", "cipherspectrum_aes256", "cipherspectrum_cha", "cipherspectrum_mix", "cstent"]
    for dataset in dataset_list:
        print(f"----------{dataset}----------")
        main(dataset)
