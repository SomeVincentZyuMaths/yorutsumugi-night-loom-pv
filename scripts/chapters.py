from direction import SHOTS, END

NAMES=('序幕 · 纺锤','经线','月相','初绽','纬线','波纹','线结','余韵','风过织面','盛放','尾声 · 回纺')


def ffmeta(start=0.,end=END):
    chunks=[';FFMETADATA1\n']
    for i,s in enumerate(SHOTS):
        low=max(start,s.start);high=min(end,SHOTS[i+1].start if i+1<len(SHOTS) else END)
        if high<=low:continue
        chunks.append(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round((low-start)*1000)}\nEND={round((high-start)*1000)}\ntitle={i+1:02d}  {NAMES[i]} / {s.name}\n')
    return ''.join(chunks)
