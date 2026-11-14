import json,re
from pathlib import Path
s=Path(__file__).resolve().parents[1]/'decoded/js/bundle.js'
s=s.read_text(encoding='utf8')
start=s.find('this.te={map:')
end=s.find('this.pe=',start)
Path('map0-bundle-excerpt.txt').write_text(s[start:end],encoding='utf8')
print('excerpt chars',end-start)
