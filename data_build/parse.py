import sys, re, zipfile, csv
WANT={'lexicalunit','lexicalrelation','relationtype','synsetrelation','unitandsynset'}
def tuples(s):
    i=s.index('VALUES ')+7; n=len(s); out=[]
    while i<n:
        if s[i]=='(':
            i+=1; row=[]; 
            while True:
                if s[i]=="'":
                    i+=1; buf=[]
                    while True:
                        c=s[i]
                        if c=='\\': buf.append({'n':'\n','t':'\t','r':'\r','0':'\0'}.get(s[i+1],s[i+1])); i+=2
                        elif c=="'":
                            if s[i+1]=="'": buf.append("'"); i+=2
                            else: i+=1; break
                        else: buf.append(c); i+=1
                    row.append(''.join(buf))
                else:
                    j=i
                    while s[j] not in ',)': j+=1
                    v=s[i:j]; row.append(None if v=='NULL' else v); i=j
                if s[i]==',': i+=1; continue
                if s[i]==')': i+=1; break
            out.append(row)
        else: i+=1
    return out
z=zipfile.ZipFile('plwn/wn.zip'); f=z.open(z.namelist()[0])
writers={}
for raw in f:
    if not raw.startswith(b'INSERT INTO `'): continue
    t=raw[13:raw.index(b'`',13)].decode()
    if t not in WANT: continue
    if t not in writers: writers[t]=csv.writer(open(f'plwn/{t}.tsv','w',newline=''),delimiter='\t')
    for r in tuples(raw.decode('utf8','replace').rstrip()): writers[t].writerow(r)
print('done',list(writers))
