import pandas as pd
import os

RAW_DIR = 'data/raw'
PROCESSED_DIR = 'data/processed'

pheno_path = os.path.join(RAW_DIR, 'phenotype_v5.txt')
pheno_df = pd.read_csv(pheno_path, sep='\t', skiprows=1, header=None, names=['Dog_ID', 'Cancer_Status'])

#SNP target
target_positions = {'72758021': 'DAPK1', '26234566': 'EYA4', '87032271': 'TRPM3'}
extracted_data = []

hmp_path = os.path.join(RAW_DIR, 'grls_chr1_biallelic.hmp.txt')

with open(hmp_path, 'r') as f:
    header = f.readline().strip().split('\t')
    dog_ids = header[11:] 
    
    for line in f:
        parts = line.strip().split('\t')
        pos = parts[3]
        
        if pos in target_positions:
            gene_name = target_positions[pos]
            genotypes = parts[11:] 
            
            for i, dog_id in enumerate(dog_ids):
                extracted_data.append({
                    'Dog_ID': dog_id,
                    'Gene': gene_name,
                    'Genotype': genotypes[i]
                })


geno_df = pd.DataFrame(extracted_data)
geno_pivot = geno_df.pivot(index='Dog_ID', columns='Gene', values='Genotype').reset_index()

# merging data
ml_dataset = pd.merge(pheno_df, geno_pivot, on='Dog_ID')

os.makedirs(PROCESSED_DIR, exist_ok=True)

output_path = os.path.join(PROCESSED_DIR, 'golden_retriever_ML_ready.csv')
ml_dataset.to_csv(output_path, index=False)
