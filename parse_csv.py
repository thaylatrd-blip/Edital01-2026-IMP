import csv
import json
import re
from collections import Counter

filename = 'newdata.csv'
with open(filename, encoding='utf-8', newline='') as f:
    reader = csv.reader(f)
    header = next(reader)
    print('header len', len(header))
    for i, h in enumerate(header):
        print(i, repr(h))
    rows = list(reader)
print('rows', len(rows))
pattern = re.compile(r'^(.*)\s*-\s*.*\(([^)]+)\)\s*$')
entries = []
for rid, row in enumerate(rows):
    modcol = row[3].strip() if len(row) > 3 else ''
    vinc = row[5].strip() if len(row) > 5 else ''
    genero = row[9].strip() if len(row) > 9 else ''
    municipio = row[14].strip() if len(row) > 14 else ''
    if not modcol:
        continue
    parts = [p.strip() for p in modcol.split(',')]
    for part in parts:
        if not part:
            continue
        m = pattern.match(part)
        if m:
            nome = m.group(1).strip()
            turno = m.group(2).strip()
        else:
            nome = part.strip()
            turno = ''
            if nome.endswith(')') and '(' in nome:
                idx = nome.rfind('(')
                turno = nome[idx+1:-1].strip()
                nome = nome[:idx].strip()
        entries.append({
            'id': rid,
            'modalidade': nome,
            'turno': turno,
            'vinculo': vinc,
            'faixa_etaria': '',
            'genero': genero,
            'municipio': municipio,
        })
print('parsed entries', len(entries))
print('sample', entries[:10])
print('modalidade counts', Counter(e['modalidade'] for e in entries))
print('turno counts', Counter(e['turno'] for e in entries))
print('vinc counts', Counter(e['vinculo'] for e in entries))
print('municipio counts', Counter(e['municipio'] for e in entries))
with open('updated_entries.json', 'w', encoding='utf-8') as out:
    json.dump(entries, out, ensure_ascii=False, indent=2)
