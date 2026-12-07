"""00a - Read the two Mendeley Data files into pickles.
Download and place in data/:
  Wave 1 (https://doi.org/10.17632/ymg9nsn6kn.2): 'final dataset.xlsx'  -> data/wave1_final_dataset.xlsx
  Wave 2 (https://doi.org/10.17632/nv2343nwsb.2): 'final_dataset.xlsx'  -> data/wave2_final_dataset.xlsx"""
import pandas as pd
from config import DATA
pd.read_excel(DATA / 'wave1_final_dataset.xlsx').to_pickle(DATA / 'w1.pkl')
pd.read_excel(DATA / 'wave2_final_dataset.xlsx').to_pickle(DATA / 'w2.pkl')
print('raw data loaded')
