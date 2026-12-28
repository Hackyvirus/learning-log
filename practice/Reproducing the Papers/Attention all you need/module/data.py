import pandas as pd
import numpy as np
import random
"""
df = pd.DataFrame({"en": ["Hi.", "Hi.", "Run!", "  "],
                   "mr": ["नमस्कार.", "नमस्कार.", "पळ!", "x"]})
# print(df)
df["en"]= df["en"].str.strip()
df["mr"] = df["mr"].str.strip()
df = df.drop_duplicates()
length = df["en"].str.split().str.len()

df = df[length <= 20]
print(df)

print(df["en"].unique())
print(df["en"].value_counts())
print(df[df["en"].isin({"Hi."})])
"""

def load_pairs(path,max_words=20):
    input_file_data = pd.read_csv(path,header=None,quoting=3,sep="\t",names=["en","mr","extra"])
    # print(input_file_data.head())
    input_file_data = input_file_data[["en","mr"]].dropna()
    # print(input_file_data.head())
    input_file_data["en"], input_file_data["mr"] = input_file_data["en"].str.strip(),input_file_data["mr"].str.strip()
    input_file_data = input_file_data[(input_file_data["en"]!="") & (input_file_data["mr"] != "")]
    input_file_data = input_file_data[(input_file_data["en"].str.split().str.len() <= max_words) & (input_file_data["mr"].str.split().str.len()<=max_words)]
    input_file_data = input_file_data.drop_duplicates().reset_index(drop=True)
    return input_file_data
    
dataset = load_pairs("mar.txt")   
        
def split_by_source(dataset:pd.DataFrame,val_size,test_size,seed):
    unique_en = dataset["en"].unique().tolist()
    # print(unique_en[:5])
    random.Random(seed).shuffle(unique_en)
    test_src, val_src , n = set(),set(),0
    counts = dataset["en"].value_counts()
    for s in unique_en:
        if n < test_size:
            test_src.add(s)
            n += counts[s]
        elif n < test_size + val_size:
            val_src.add(s)
            n += counts[s]
        else:
            break
    test = dataset[dataset["en"].isin(test_src)]
    val = dataset[dataset["en"].isin(val_src)]
    train = dataset[~dataset["en"].isin(test_src | val_src)]
    return test.reset_index(drop=True), val.reset_index(drop=True), train.reset_index(drop=True)
    
    
a,b,c = split_by_source(dataset,2000,2000,42)
print(a)
print(b)
print(c.shape)