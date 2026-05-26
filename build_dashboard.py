import pandas as pd
import json
import re

df = pd.read_excel("Uploads/EDITAL DE INSCRIÇÃO Nº 001_2026 - Instituto Meninos do Por do Sol (respostas).xlsx")

# Clean Idade column - extract numeric value
def parse_idade(val):
    if pd.isna(val):
        return None
    s = str(val).strip()
    m = re.search(r'(\d+)', s)
    return int(m.group(1)) if m else None

df['Idade_num'] = df['Idade'].apply(parse_idade)

# Age groups
def age_group(age):
    if age is None or pd.isna(age):
        return 'Não informado'
    if age <= 6: return '0-6 anos'
    if age <= 12: return '7-12 anos'
    if age <= 17: return '13-17 anos'
    if age <= 25: return '18-25 anos'
    if age <= 49: return '26-49 anos'
    return '50+ anos'

df['Faixa_Etaria'] = df['Idade_num'].apply(age_group)

# Short vínculo labels
vinculo_col = 'Qual o vínculo do candidato à vaga, com o Instituto Meninos do Pôr do Sol?'
vinculo_map = {
    'Com matrícula ativa e frequentando aulas no Instituto': 'Matrícula Ativa',
    'Ex-aluno (a) que já participou anteriormente de projetos, mas não está atualmente matriculado (a)': 'Ex-aluno(a)',
    'Novo (a) candidato (a) que não possui vínculo anterior com o Instituto': 'Novo(a) Candidato(a)'
}
df['Vinculo'] = df[vinculo_col].map(vinculo_map).fillna(df[vinculo_col])

# Parse modalidades - extract modality name and turno
def parse_modalidades(val):
    if pd.isna(val):
        return []
    items = [x.strip() for x in str(val).split(',')]
    results = []
    for item in items:
        # Extract turno from parentheses at end
        turno_match = re.search(r'\((Matutino|Vespertino|Noturno)\)\s*$', item)
        turno = turno_match.group(1) if turno_match else 'Não informado'
        # Extract modality name (everything before the age range part)
        mod = re.sub(r'\s*-\s*\d+.*$', '', item).strip()
        if not mod:
            mod = item.strip()
        results.append({'modalidade': mod, 'turno': turno, 'full': item})
    return results

# Build exploded data as JSON for the dashboard
records = []
for idx, row in df.iterrows():
    mods = parse_modalidades(row['MODALIDADES / TURNO'])
    vinculo = row['Vinculo']
    faixa = row['Faixa_Etaria']
    genero = row['Gênero'] if pd.notna(row['Gênero']) else 'Não informado'
    municipio = row['Cidade / Bairro'] if pd.notna(row['Cidade / Bairro']) else 'Não informado'
    
    if not mods:
        records.append({
            'id': idx,
            'modalidade': 'Não informado',
            'turno': 'Não informado',
            'vinculo': vinculo,
            'faixa_etaria': faixa,
            'genero': genero,
            'municipio': municipio
        })
    else:
        for m in mods:
            records.append({
                'id': idx,
                'modalidade': m['modalidade'],
                'turno': m['turno'],
                'vinculo': vinculo,
                'faixa_etaria': faixa,
                'genero': genero,
                'municipio': municipio
            })

# Get unique values for filters
vinculos = sorted(df['Vinculo'].dropna().unique().tolist())
turnos = sorted(set(r['turno'] for r in records))
faixas_order = ['0-6 anos', '7-12 anos', '13-17 anos', '18-25 anos', '26-49 anos', '50+ anos', 'Não informado']
faixas = [f for f in faixas_order if f in set(r['faixa_etaria'] for r in records)]
generos = sorted(df['Gênero'].dropna().unique().tolist())
municipios = sorted(df['Cidade / Bairro'].dropna().unique().tolist())

print(f"Total records (exploded): {len(records)}")
print(f"Vinculos: {vinculos}")
print(f"Turnos: {turnos}")
print(f"Faixas: {faixas}")
print(f"Generos: {generos}")
print(f"Municipios: {municipios}")

# Check modality names
mods_unique = sorted(set(r['modalidade'] for r in records))
print(f"Modalidades: {mods_unique}")

# Save data as JSON
data_json = json.dumps(records, ensure_ascii=False)
filters_json = json.dumps({
    'vinculos': vinculos,
    'turnos': turnos,
    'faixas': faixas,
    'generos': generos,
    'municipios': municipios
}, ensure_ascii=False)

with open('/home/ubuntu/dashboard_data.json', 'w') as f:
    f.write(data_json)
with open('/home/ubuntu/dashboard_filters.json', 'w') as f:
    f.write(filters_json)

print("\nData saved!")
