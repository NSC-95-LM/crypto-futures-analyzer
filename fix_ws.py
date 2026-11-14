filepath = r'C:\Users\Nishesh\OneDrive\Desktop\NSC DOCS\004. NSC TuteDude\Web Development\Mini Projects\crypto-futures-analyzer\frontend\src\App.jsx'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f'Total lines before: {len(lines)}')

# Find the broken double-setSelectedLivePrice block by searching for the first line of it
start_idx = None
for i, line in enumerate(lines):
    if 'Stable price: use REF' in line or 'STABLE PRICE FIX' in line:
        start_idx = i
        break

if start_idx is None:
    # Try alternate search
    for i, line in enumerate(lines):
        if 'const sym = selectedSymbolRef.current;' in line:
            # check if previous line is in WS handler (inside ws.onmessage)
            start_idx = i - 1  # include the comment before
            break

print(f'Block start at line {start_idx + 1}')

# Find end: look for '              }\n' closing the if(priceMap.has(sym)) block
end_idx = None
for i in range(start_idx + 1, min(start_idx + 30, len(lines))):
    if lines[i].rstrip() == '              }':
        end_idx = i + 1
        break

print(f'Block end at line {end_idx}')
print('OLD BLOCK:')
for i, l in enumerate(lines[start_idx:end_idx], start=start_idx+1):
    print(f'  {i}: {repr(l)}')

new_block = '''\
              // STABLE PRICE: ref-based, single setState, prevPriceRef for direction
              const sym = selectedSymbolRef.current;
              if (priceMap.has(sym)) {
                const liveP = priceMap.get(sym);
                const prevP = prevPriceRef.current;
                prevPriceRef.current = liveP;
                if (prevP !== null && prevP !== liveP) {
                  setLivePriceFlash(liveP > prevP ? 'up' : 'down');
                  setTimeout(() => setLivePriceFlash(null), 350);
                }
                setSelectedLivePrice(liveP);
              }
'''

lines[start_idx:end_idx] = [new_block]

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print(f'Total lines after: {len(lines)}')
print('NEW BLOCK:')
print(new_block)
print('SUCCESS')

