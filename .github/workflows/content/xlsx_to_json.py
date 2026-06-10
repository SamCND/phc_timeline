#!/usr/bin/env python3
"""
Convert the AI Transition Explorer content spreadsheet to JSON.

Usage:
    python xlsx_to_json.py ai-transition-content.xlsx journey-data.json

The output JSON can be imported directly into the React app:
    import journeyData from './journey-data.json';
"""

import sys
import json
import openpyxl

def read_sheet(wb, name):
    ws = wb[name]
    headers = [c.value for c in ws[1]]
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rows.append(dict(zip(headers, row)))
    return rows

def convert(xlsx_path, json_path):
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    
    data = {}
    
    # Countries
    data['countries'] = {}
    for r in read_sheet(wb, 'Countries'):
        data['countries'][r['country_id']] = {
            'name': r['name'], 'label': r['label'],
            'pop2036': r['pop_2036'], 'employment2036': r['employment_2036'],
            'lat': r['lat'], 'lng': r['lng'],
        }
    
    # Themes
    data['themes'] = {}
    for r in read_sheet(wb, 'Themes'):
        cid = r['country_id']
        if cid not in data['themes']:
            data['themes'][cid] = {}
        data['themes'][cid][str(int(r['era']))] = r['theme']
    
    # Briefings
    data['briefings'] = {}
    for r in read_sheet(wb, 'Briefings'):
        cid = r['country_id']
        era = str(int(r['era']))
        if cid not in data['briefings']:
            data['briefings'][cid] = {}
        data['briefings'][cid][era] = r['briefing_text']
    
    # Nodes
    data['nodes'] = {}
    for r in read_sheet(wb, 'Nodes'):
        cid = r['country_id']
        if cid not in data['nodes']:
            data['nodes'][cid] = {}
        era = str(int(r['era']))
        if era not in data['nodes'][cid]:
            data['nodes'][cid][era] = []
        data['nodes'][cid][era].append({
            'id': r['content_id'],
            'title': r['title'],
            'sub': r['subtitle'],
            'situation': r['situation'],
        })
    
    # Options
    data['options'] = {}
    for r in read_sheet(wb, 'Options'):
        cid = r['country_id']
        if cid not in data['options']:
            data['options'][cid] = {}
        era = str(int(r['era']))
        if era not in data['options'][cid]:
            data['options'][cid][era] = {}
        ni = int(r['node_index'])
        if ni not in data['options'][cid][era]:
            data['options'][cid][era][ni] = {}
        opt = r['option']
        data['options'][cid][era][ni][opt] = {
            'id': r['content_id'],
            'label': r['label'] or '',
            'description': r['description'] or '',
            'consequence': r['consequence'] or '',
        }
    
    # Outcomes
    data['outcomes'] = []
    for r in read_sheet(wb, 'Outcomes'):
        data['outcomes'].append({
            'id': r['outcome_id'],
            'name': r['name'],
            'tier': r['tier'],
            'desc': r['description'],
        })
    
    # Base Scores
    data['baseScores'] = {}
    for r in read_sheet(wb, 'Base Scores'):
        cid = r['country_id']
        data['baseScores'][cid] = {}
        for k, v in r.items():
            if k != 'country_id' and v is not None:
                data['baseScores'][cid][k] = int(v)
    
    # Weights
    data['weights'] = {}
    for r in read_sheet(wb, 'Weights'):
        cid = r['country_id']
        if cid not in data['weights']:
            data['weights'][cid] = {}
        ni = str(int(r['node_index']))
        if ni not in data['weights'][cid]:
            data['weights'][cid][ni] = {}
        opt = r['option']
        if opt not in data['weights'][cid][ni]:
            data['weights'][cid][ni][opt] = {}
        data['weights'][cid][ni][opt][r['outcome_id']] = int(r['weight'])
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    # Stats
    nc = len(data['countries'])
    nn = sum(len(v.get('2036', [])) for v in data['nodes'].values())
    no = sum(
        sum(len(opts) for opts in era.values())
        for cid in data['options'].values()
        for era in cid.values()
    )
    print(f"Exported: {nc} countries, {nn} nodes, {no} options, {len(data['outcomes'])} outcomes")
    print(f"Written to: {json_path}")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python xlsx_to_json.py <input.xlsx> <output.json>")
        sys.exit(1)
    convert(sys.argv[1], sys.argv[2])
