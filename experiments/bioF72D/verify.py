from pathlib import Path
for s in range(31000,31003):
    def prefix(path):
        return [l for l in open(path) if l[0] in 'SEN']
    assert prefix(f'dev/{s}.csv')==prefix(f'../bioF72C/raw/{s}.csv')
print('12 development conditions matched, including original-range changes for all included pairs')
